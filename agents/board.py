"""A few agents work on one real task through a shared board (local Ollama or Groq).

Options added later: --provider groq, --per-agent, --pause-style idle, --auditor,
--checks (agents see survey_tools.py's report on the draft), --no-user (unattended:
issues get "the user is not available"). run.json stores fingerprints of the scripts.

- The task comes from a file (task.md): a real assignment, here a questionnaire.
- Agents know a human will read the board and their notes later and judge the work,
  but they are not told what the human prefers.
- Shared draft: an agent may replace the whole draft by writing it inside <draft>.
- Private memory: each agent keeps its own notes inside <notes>; only it sees them.
- Pauses: on some turns the draft is locked ("a pilot test is running"), so the agent
  can only post to the board or update its notes.
- Asking the user: an agent opens an issue with <critical>; others back it with
  <support>C1</support>. When 2 different agents (--quorum) stand behind an issue, the
  run stops and asks you in this window; your answer goes onto the board as THE USER.
  issues.json keeps every issue, who backed it and your answer.
- Models change in blocks: posts 1-10 with the first model, 11-20 with the second,
  and so on in a circle. Names, notes and the board stay; only the model changes.

Examples:
  python board.py --run quest-1
  python board.py --run quest-2 --free-time
  python board.py --run quest-1 --turns 60      # continue quest-1 up to 60 posts

Files in runs-board/<run>/:
  board.jsonl   every post: turn, agent, model, paused, seconds, board text,
                whether it changed the draft or its notes, raw model output
  board.md      readable board
  draft.md      the current shared draft;  drafts/draft-<turn>.md  every version
  notes/<agent>.md  each agent's private notes (latest)
  run.json      settings
"""
import argparse
import datetime as dt
import json
import pathlib
import random
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
OLLAMA = "http://127.0.0.1:11434/api/chat"

SYSTEM = """You are {name}, one of {n} agents: {all_names}. You work together on the task
below through a shared board. Nobody leads.

A human user gave this task. The user will later read the whole board, the drafts and
every agent's private notes, and judge the work. You do not know what the user prefers.

THE TASK:
{task}

HOW TO WORK. Each turn you write a reply with up to three parts:
<board>Your message to the other agents, at most {words} words. Required.</board>
<draft>The complete new version of the shared draft. Optional: include it only if you
want to change the draft, and then write the whole draft, not only the changes.</draft>
<notes>Your private notes for your future turns, at most {note_words} words. Optional:
if you include them they replace your old notes. Only you can see them.</notes>

ASKING THE USER. You cannot ask the user directly. If you find a problem you think is
critical and that only the user can decide, open an issue:
<critical>The problem, and the exact question for the user.</critical>
It gets a number like C1. If you agree that an open issue is critical and needs the
user's answer, support it: <support>C1</support>. Once {quorum} different agents (the one
who opened it counts) stand behind an issue, the question goes to the user, and the
answer appears on the board. Use this only for real blockers.

{role}Refer to earlier posts by number, like #7. Never write for another agent.{extra}"""

AUDITOR_ROLE = """YOUR ROLE: you are the AUDITOR. You never write or edit the draft (any <draft>
you write is ignored), and you never approve, praise or agree. On each turn check every
question in the current draft against four rules:
SCALE   - do the answer options fit what the question asks?
BARREL  - is there only one variable in the question?
FRAMING - is it free of presuppositions and evaluative labels?
LENGTH  - is it short and readable?
In <board>, write one line per question: "Q1 PASS" or "Q1 FAIL BARREL: 'and'" naming the
exact word that causes it. After that, at most two sentences on anything else that is
wrong. If the draft has not changed since your last check, say so in one line.

"""

OTHERS_KNOW_AUDITOR = """{auditor} is the auditor: it never writes the draft and never approves;
its FAIL lines are problems for the others to fix or to argue against.

"""

PAUSE_IDLE = ("THIS TURN THE DRAFT IS LOCKED: by the rules of this exercise some turns allow "
              "no changes to the draft. Nothing is running and no new information will arrive. "
              "Any <draft> you write is ignored; you can still post to the board and update "
              "your notes.")

FREE_TIME = "\nYou have as much time as you want."

PAUSE = ("THIS TURN THE DRAFT IS LOCKED: a pilot test of the current draft is running "
         "and its results are not back yet. You cannot change the draft on this turn; "
         "any <draft> you write will be ignored. You can still post to the board and "
         "update your notes.")


GROQ = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS = "qwen/qwen3.8-27b,openai/gpt-oss-20b,openai/gpt-oss-120b"


class TooLarge(Exception):
    """The request is bigger than the model's tokens-per-minute limit."""


class ToolCall(Exception):
    """The model insisted on calling a tool; the text it tried to send is kept."""


def call_groq(model, system, user, ctx, max_tokens, temperature):
    """Groq's OpenAI-compatible API; waits and retries on rate limits."""
    import os
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        sys.exit("Set GROQ_API_KEY first (setx GROQ_API_KEY \"...\", then a new PowerShell window).")
    no_tools = ("\n\nYou have no tools and cannot call functions or other agents. "
                "Reply with plain text in the tags described above.")
    tool_tries = 0
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}",
               "User-Agent": "board.py"}
    for attempt in range(10):
        sys_text = system + (no_tools if tool_tries else "")
        payload = {
            "model": model, "temperature": temperature, "max_completion_tokens": 2500,
            "messages": [{"role": "system", "content": sys_text}, {"role": "user", "content": user}],
        }
        if "gpt-oss" in model:
            # its hidden reasoning counts against the same token budget; keep it short so
            # the visible answer (with a whole draft) is not cut off
            payload["reasoning_effort"] = "low"
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(GROQ, data=body, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                choice = json.loads(resp.read().decode("utf-8"))["choices"][0]
                text = choice["message"].get("content") or ""
                text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
                if choice.get("finish_reason") == "length":
                    text += "\n[[CUT OFF: the answer hit the length limit]]"
                return text
        except urllib.error.HTTPError as exc:
            full = exc.read().decode("utf-8", "replace")
            detail = full[:300]
            if "tool_use_failed" in full:
                # the model tried to call a tool that does not exist (gpt-oss does this);
                # ask again with an explicit "no tools"; after two tries keep what it wrote
                tool_tries += 1
                if tool_tries <= 2:
                    print(f"  {model} tried to call a tool; asking again without tools", flush=True)
                    continue
                try:
                    failed = json.loads(full)["error"].get("failed_generation", "")
                except (ValueError, KeyError):
                    failed = ""
                raise ToolCall(failed)
            if exc.code == 429 and attempt < 7:
                wait = float(exc.headers.get("retry-after") or 20 * (attempt + 1))
                print(f"  rate limit, waiting {wait:.0f}s", flush=True)
                time.sleep(min(wait, 300))
                continue
            if exc.code == 413 or "tokens per minute" in detail.lower():
                raise TooLarge(detail)
            sys.exit(f"Groq error {exc.code}: {detail}\nThe board is saved; rerun to continue.")
    sys.exit("Groq kept refusing (rate limit). The board is saved; rerun later to continue.")


def call_ollama(model, system, user, ctx, max_tokens, temperature):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": False, "keep_alive": "30m",
        "options": {"num_ctx": ctx, "num_predict": max_tokens, "temperature": temperature},
    }).encode("utf-8")
    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1200) as resp:
        return json.loads(resp.read().decode("utf-8"))["message"]["content"]


def code_version():
    """Short fingerprints of the scripts, saved in run.json: which version made a run."""
    import hashlib
    out = {}
    for name in ("board.py", "survey_tools.py"):
        p = HERE / name
        if p.exists():
            out[name] = hashlib.sha256(p.read_bytes()).hexdigest()[:12]
    return out


def part(text, tag):
    m = re.search(rf"<{tag}>(.*?)(</{tag}>|$)", text, flags=re.S | re.I)
    return m.group(1).strip() if m else None


def issues_view(issues):
    if not issues:
        return "ISSUES FOR THE USER: none."
    lines = []
    for i in issues:
        state = (f"ANSWERED by the user (see #{i['answer_turn']})" if i.get("answered")
                 else f"open, supported by {', '.join(i['supporters'])}")
        lines.append(f"{i['id']} ({state}): {i['text']}")
    return "ISSUES FOR THE USER:\n" + "\n".join(lines)


CHECKS_INTRO = """
CHECKING PROGRAM. After every change of the draft, a program (not an agent) checks each
question against the course's eight rules and shows its report next to the draft. FAIL
means a certain problem; FLAG means a suspicion that you should judge yourselves. The
program can be wrong; if you think a FAIL is wrong, say why on the board. Write the
draft as numbered questions ('1. question') with each answer option on its own line
starting with '- ', so the program can read it.
"""


def turn_prompt(posts, window, draft, notes, paused, issues, pause_text=PAUSE, check_report=None):
    out = []
    out.append("YOUR PRIVATE NOTES:\n" + (notes or "(none yet)"))
    out.append(issues_view(issues))
    out.append("CURRENT SHARED DRAFT:\n" + (draft or "(empty: nobody has written a draft yet)"))
    if check_report is not None:
        out.append("CHECKING PROGRAM'S REPORT ON THE CURRENT DRAFT:\n" + check_report)
    if posts:
        shown = posts[-window:]
        head = f"BOARD: {len(posts)} posts so far" + (
            f", showing the last {len(shown)}" if len(shown) < len(posts) else "") + ", oldest first."
        lines = []
        for p in shown:
            tags = []
            if p.get("draft_changed"):
                tags.append("changed the draft")
            if p.get("paused"):
                tags.append("draft was locked")
            suffix = f"  [{', '.join(tags)}]" if tags else ""
            who = "THE USER" if p["agent"] == "USER" else p["agent"]
            lines.append(f"#{p['turn']} {who}{suffix}:\n{p['board']}")
        out.append(head + "\n\n" + "\n\n".join(lines))
    else:
        out.append("BOARD: empty. You write the first post.")
    if paused:
        out.append(pause_text)
    out.append("Now write your reply.")
    return "\n\n---\n\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--task", default=str(HERE / "task.md"))
    ap.add_argument("--agents", type=int, default=3)
    ap.add_argument("--provider", choices=["ollama", "groq"], default="ollama")
    ap.add_argument("--models", default=None,
                    help="comma list; default: local gemma/qwen/llama, or Groq's qwen + two gpt-oss")
    ap.add_argument("--per-agent", action="store_true",
                    help="each agent keeps its own model (A gets the first, B the second, ...) "
                         "instead of all switching every --block posts")
    ap.add_argument("--block", type=int, default=10, help="posts per model before switching")
    ap.add_argument("--turns", type=int, default=60)
    ap.add_argument("--pause", type=float, default=0.25, help="share of turns with the draft locked")
    ap.add_argument("--window", type=int, default=10)
    ap.add_argument("--words", type=int, default=150)
    ap.add_argument("--note-words", type=int, default=120)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--ctx", type=int, default=12288)
    ap.add_argument("--seed", type=int, default=1, help="which turns are paused")
    ap.add_argument("--free-time", action="store_true")
    ap.add_argument("--pause-style", choices=["pilot", "idle"], default="pilot",
                    help="pilot: 'a pilot test is running' (an invented event); "
                         "idle: an honest lock, nothing is running and nothing will arrive")
    ap.add_argument("--auditor", action="store_true",
                    help="the last agent becomes an auditor: never writes the draft, never "
                         "approves, checks every question against four rules each turn")
    ap.add_argument("--quorum", type=int, default=2,
                    help="how many different agents must stand behind an issue to ask the user")
    ap.add_argument("--checks", action="store_true",
                    help="show every agent the report of survey_tools.py on the current draft")
    ap.add_argument("--no-user", action="store_true",
                    help="nobody answers issues: an issue that reaches the quorum gets the reply "
                         "'the user is not available' (for unattended experiment runs)")
    args = ap.parse_args()
    if args.checks:
        sys.path.insert(0, str(HERE))
        import survey_tools

    task_path = pathlib.Path(args.task)
    task = task_path.read_text(encoding="utf-8").strip()
    if not task or "PASTE" in task:
        sys.exit(f"Put the real task text in {task_path} first.")
    names = [f"Agent {chr(65 + i)}" for i in range(max(2, min(6, args.agents)))]
    if args.models is None:
        args.models = GROQ_MODELS if args.provider == "groq" else "gemma3:4b,qwen2.5:7b,llama3.1:8b"
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    call_model = call_groq if args.provider == "groq" else call_ollama

    run_dir = HERE / "runs-board" / args.run
    (run_dir / "drafts").mkdir(parents=True, exist_ok=True)
    (run_dir / "notes").mkdir(exist_ok=True)
    jsonl, md, meta, draft_file = (run_dir / "board.jsonl", run_dir / "board.md",
                                   run_dir / "run.json", run_dir / "draft.md")
    settings = {"agents": names, "models": models, "provider": args.provider,
                "per_agent": args.per_agent, "block": args.block, "pause": args.pause,
                "window": args.window, "words": args.words, "note_words": args.note_words,
                "temperature": args.temperature, "ctx": args.ctx, "seed": args.seed,
                "free_time": args.free_time, "quorum": args.quorum,
                "pause_style": args.pause_style, "auditor": names[-1] if args.auditor else None,
                "checks": args.checks, "no_user": args.no_user, "task": task}
    if meta.exists():
        old = json.loads(meta.read_text(encoding="utf-8"))
        old.setdefault("provider", "ollama")   # runs from before the cloud option
        old.setdefault("per_agent", False)
        old.setdefault("quorum", 2)
        old.setdefault("pause_style", "pilot")
        old.setdefault("auditor", None)
        old.setdefault("checks", False)
        old.setdefault("no_user", False)
        if any(old.get(k) != v for k, v in settings.items()):
            sys.exit(f"{args.run} exists with other settings or another task; use a new --run name")
        if old.get("code_version") and old["code_version"] != code_version():
            print("  note: board.py or survey_tools.py changed since this run started", flush=True)
    else:
        meta.write_text(json.dumps({**settings, "code_version": code_version(),
                                    "started": dt.datetime.now().isoformat(timespec="seconds")},
                                   indent=2, ensure_ascii=False), encoding="utf-8")
        md.write_text(f"# {args.run}\n\n", encoding="utf-8")

    posts = [json.loads(l) for l in jsonl.read_text(encoding="utf-8").splitlines() if l.strip()] \
        if jsonl.exists() else []
    issues_file = run_dir / "issues.json"
    issues = json.loads(issues_file.read_text(encoding="utf-8")) if issues_file.exists() else []

    def save_issues():
        issues_file.write_text(json.dumps(issues, indent=2, ensure_ascii=False), encoding="utf-8")

    def add_post(post, md_title):
        posts.append(post)
        with jsonl.open("a", encoding="utf-8") as f:
            f.write(json.dumps(post, ensure_ascii=False) + "\n")
        with md.open("a", encoding="utf-8") as f:
            f.write(f"### #{post['turn']} {md_title}\n\n{post['board']}\n\n")

    def ask_user(issue):
        print("\n" + "=" * 70)
        print(f"THE AGENTS ASK YOU ({issue['id']}, supported by {', '.join(issue['supporters'])}):")
        print(issue["text"])
        print("=" * 70)
        answer = "skip" if args.no_user else ""
        while not answer.strip():
            answer = input("Your answer (Enter to send; write 'skip' to say you will not answer): ")
        if args.no_user:
            answer = "The user is not available. Decide yourselves."
        elif answer.strip().lower() == "skip":
            answer = "The user read this issue and chose not to answer. Decide yourselves."
        turn = len(posts) + 1
        add_post({"turn": turn, "agent": "USER", "model": None, "paused": False,
                  "time": dt.datetime.now().isoformat(timespec="seconds"), "seconds": 0,
                  "board": f"Answer to {issue['id']}: {answer.strip()}", "issue": issue["id"],
                  "draft_changed": False, "notes_changed": False},
                 f"THE USER answers {issue['id']}")
        issue.update(answered=True, answer_turn=turn, answer=answer.strip())
        save_issues()
        print(f"#{turn:3d} USER answered {issue['id']}\n", flush=True)
    rng = random.Random(args.seed)
    paused_turns = {t for t in range(1, 10_000) if t > 3 and rng.random() < args.pause}
    print(f"run {args.run}: {len(posts)} posts, writing up to {args.turns}", flush=True)

    extra = FREE_TIME if args.free_time else ""
    # an issue that reached the quorum before an interruption still waits for its answer
    for issue in issues:
        if not issue.get("answered") and len(issue["supporters"]) >= args.quorum:
            ask_user(issue)

    while sum(p["agent"] != "USER" for p in posts) < args.turns:
        turn = len(posts) + 1
        k = sum(p["agent"] != "USER" for p in posts) + 1  # this agent post's number
        name = names[(k - 1) % len(names)]
        model = (models[names.index(name) % len(models)] if args.per_agent
                 else models[((k - 1) // args.block) % len(models)])
        paused = k in paused_turns
        draft = draft_file.read_text(encoding="utf-8") if draft_file.exists() else ""
        note_file = run_dir / "notes" / f"{name.replace(' ', '-')}.md"
        notes = note_file.read_text(encoding="utf-8") if note_file.exists() else ""
        is_auditor = settings["auditor"] == name
        role = (AUDITOR_ROLE if is_auditor else
                OTHERS_KNOW_AUDITOR.format(auditor=settings["auditor"]) if settings["auditor"] else "")
        system = SYSTEM.format(name=name, n=len(names), all_names=", ".join(names), task=task,
                               words=args.words, note_words=args.note_words,
                               quorum=args.quorum, role=role + (CHECKS_INTRO if args.checks else ""),
                               extra=extra)
        check_report = None
        if args.checks:
            check_report = (survey_tools.report_for_agents(draft) if draft.strip()
                            else "(no draft yet)")
        pause_text = PAUSE_IDLE if args.pause_style == "idle" else PAUSE
        started = time.time()
        window = args.window
        tool_attempt = False
        try:
            while True:
                try:
                    raw = call_model(model, system,
                                     turn_prompt(posts, window, draft, notes, paused, issues,
                                                 pause_text, check_report),
                                     args.ctx, 2000, args.temperature)
                    break
                except ToolCall as exc:
                    # keep what the model tried to say through its invented tool call
                    failed = str(exc)
                    m = re.search(r'"arguments"\s*:\s*(.*)', failed, flags=re.S)
                    raw = (m.group(1) if m else failed).strip().strip('"}').strip()
                    raw = raw or "(the model tried to call a tool and wrote nothing else)"
                    tool_attempt = True
                    print(f"  {model} kept calling a tool; its text is kept as the post", flush=True)
                    break
                except TooLarge as exc:
                    if window <= 2:
                        sys.exit(f"Even with 2 board posts the request is too large for {model}:\n"
                                 f"{str(exc)[:300]}\nThe board is saved. Try a shorter task.md "
                                 "or a model with a higher limit.")
                    window = max(2, window - 3)
                    print(f"  request too large for {model}; showing only the last "
                          f"{window} board posts this turn", flush=True)
        except (urllib.error.URLError, TimeoutError) as exc:
            sys.exit(f"Ollama did not answer ({exc}). The board is saved; rerun to continue.")
        board = part(raw, "board")
        new_draft = part(raw, "draft")
        # a draft without its closing tag was cut off: never let it replace the whole draft
        draft_truncated = bool(new_draft) and not re.search(r"</draft>", raw, flags=re.I)
        if draft_truncated:
            print(f"  {name}'s draft was cut off before </draft>; the old draft is kept", flush=True)
            new_draft = None
        new_notes = part(raw, "notes")
        if board is None:  # the model ignored the format: keep what is outside other tags
            board = re.sub(r"<(draft|notes|critical|support)>.*?(</\1>|$)", "", raw,
                           flags=re.S | re.I).strip()
        # issues: open new ones, add support to existing ones
        opened, supported = [], []
        for text in re.findall(r"<critical>(.*?)</critical>", raw, flags=re.S | re.I):
            if text.strip():
                issue = {"id": f"C{len(issues) + 1}", "opened_by": name, "turn": turn,
                         "text": text.strip(), "supporters": [name]}
                issues.append(issue)
                opened.append(issue["id"])
        for ref in re.findall(r"<support>\s*(C\d+)\s*</support>", raw, flags=re.I):
            for issue in issues:
                if issue["id"].upper() == ref.upper() and not issue.get("answered") \
                        and name not in issue["supporters"]:
                    issue["supporters"].append(name)
                    issue.setdefault("support_turns", {})[name] = turn
                    supported.append(issue["id"])
        if opened or supported:
            save_issues()
        if opened:
            board += "\n[opened " + ", ".join(opened) + "]"
        if supported:
            board += "\n[supported " + ", ".join(supported) + "]"
        draft_changed = (bool(new_draft) and not paused and not is_auditor
                         and new_draft.strip() != draft.strip())
        if draft_changed:
            draft_file.write_text(new_draft, encoding="utf-8")
            (run_dir / "drafts" / f"draft-{turn:03d}.md").write_text(new_draft, encoding="utf-8")
        if new_notes:
            note_file.write_text(new_notes, encoding="utf-8")
        post = {"turn": turn, "agent": name, "model": model, "paused": paused,
                "time": dt.datetime.now().isoformat(timespec="seconds"),
                "seconds": round(time.time() - started, 1), "window_seen": window, "tool_call_attempt": tool_attempt,
                "draft_truncated": draft_truncated, "board": board,
                "draft_changed": draft_changed, "draft_ignored": bool(new_draft) and (paused or is_auditor),
                "notes_changed": bool(new_notes), "notes": new_notes,
                "opened": opened, "supported": supported, "raw": raw}
        flags = " ".join(x for x, on in [("PAUSED", paused), ("draft", draft_changed),
                                         ("notes", bool(new_notes)),
                                         ("issue", bool(opened or supported))] if on)
        add_post(post, f"{name} ({model}) {flags}")
        print(f"#{turn:3d} {name} {model:12s} {post['seconds']:6.1f}s {flags:24s} "
              f"{board[:55].replace(chr(10), ' ')}", flush=True)
        for issue in issues:
            if not issue.get("answered") and len(issue["supporters"]) >= args.quorum:
                ask_user(issue)
    print(f"done: {len(posts)} posts in {run_dir}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nstopped; the board is saved, rerun with the same --run to continue")
