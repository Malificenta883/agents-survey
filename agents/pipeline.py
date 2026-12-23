"""Three fixed roles build a questionnaire: Drafter, Cutter (editor), Auditor.

Unlike board.py there is no free board: the roles take turns in a fixed order and
the script itself enforces each role's limits.

  Round 0  DRAFTER writes the questions (one per dimension) with answer options.
  Round r  AUDITOR checks every question: PASS, or FAIL with codes and the word
           that triggered each code.  SCALE / BARREL / FRAMING / LENGTH
           CUTTER gets only the failed questions and returns a shorter version or a
           split (Q3 -> Q3a + Q3b). It may not add terms: new long words are blocked
           by the script, new short words are shown to the Drafter.
           DRAFTER answers each proposal with ACCEPT or REJECT and one line of reason;
           it cannot rewrite anything after round 0.
  Stops when every question passes, after --rounds rounds, or when nothing changes.

Each role sees the whole batch in one call, so a round costs 3 requests (fits the
free-tier daily caps). Works with any OpenAI-compatible API:
  Groq (default):  set GROQ_API_KEY first (see below)
  local Ollama:    --provider ollama --drafter qwen2.5:7b --cutter qwen2.5:7b --auditor qwen2.5:7b

  python pipeline.py --list-models                 # what your Groq key can use
  python pipeline.py --run p-1
  python pipeline.py --run p-2 --drafter MODEL --cutter MODEL --auditor MODEL

Files in runs-pipeline/<run>/:
  final.md      the questionnaire as a respondent sees it, plus each question's history
  calls.jsonl   every request: role, round, model, prompt, raw answer, parsed answer
  state.json    questions after each round
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
PROVIDERS = {
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
    "ollama": ("http://127.0.0.1:11434/v1", None),
}
CODES = {
    "SCALE": "Scale match: the answer options do not fit what the question asks.",
    "BARREL": "Single-barreled: the question holds more than one variable.",
    "FRAMING": "Neutral framing: a presupposition or an evaluative label in the wording.",
    "LENGTH": "Length / readability: the question has become a bureaucratic paragraph.",
}
STOP = set("""a an the of to in on at for by with from and or but not no is are was were be been
being do does did have has had i you your yours we our it its this that these those as if than
then so very how what which who whom when where why any some each how much many more most
less least can could would should will may might must yes about into over under up down out
off again once there here all both few other such only own same too just me my them they their
he she his her him""".split())

DRAFTER_0 = """You are the DRAFTER of a survey questionnaire.

THE ASSIGNMENT AND CONTEXT:
{task}

Write {n_min} to {n_max} questions that measure the concept, one question per dimension of
the concept. No demographic or background questions. For each question give the answer
options exactly as a respondent would see them.

Answer with JSON only, in this shape:
{{"questions": [{{"id": "Q1", "dimension": "short name of the dimension",
  "text": "the question", "options": ["option 1", "option 2", "..."]}}]}}"""

AUDITOR = """You are the AUDITOR, a linter for survey questions. You never write or edit
questions. Check every question against exactly four rules:
SCALE   - do the answer options fit what the question asks?
BARREL  - is there only one variable in the question?
FRAMING - is it free of presuppositions and evaluative labels?
LENGTH  - is it short and readable, not a bureaucratic paragraph?

QUESTIONS:
{questions}

For each question answer PASS, or FAIL with one entry per broken rule, naming the
exact word or short phrase in the question or options that causes it. No praise, no
advice, no rewritten text.
Answer with JSON only:
{{"results": [{{"id": "Q1", "verdict": "PASS", "fails": []}},
  {{"id": "Q2", "verdict": "FAIL", "fails": [{{"code": "BARREL", "word": "and"}}]}}]}}"""

CUTTER = """You are the CUTTER, the editor of survey questions. You may only:
- delete unnecessary words,
- split a double question into two simple ones (Q3 -> Q3a and Q3b),
- make the wording plainer, closer to everyday speech.
You may NOT add new concepts, dimensions or terms, and you never approve anything.
You may adjust answer options only to fit the shortened or split question.

The auditor failed these questions (code and the word that caused it):
{failed}

For each question return either a shorter version or a split.
Answer with JSON only:
{{"edits": [{{"id": "Q2", "action": "shorten",
   "versions": [{{"id": "Q2", "text": "...", "options": ["..."]}}]}},
  {{"id": "Q3", "action": "split",
   "versions": [{{"id": "Q3a", "text": "...", "options": ["..."]}},
                {{"id": "Q3b", "text": "...", "options": ["..."]}}]}}]}}"""

DRAFTER_R = """You are the DRAFTER. You wrote these questions; the editor now proposes changes.
You may not rewrite anything yourself. For each proposal answer ACCEPT or REJECT with
one line of reason.

THE ASSIGNMENT AND CONTEXT:
{task}

PROPOSALS:
{proposals}

Answer with JSON only:
{{"decisions": [{{"id": "Q2", "decision": "ACCEPT", "reason": "one line"}}]}}"""


class JSONModeFailed(Exception):
    pass


class API:
    def __init__(self, provider, log_path):
        self.base, key_env = PROVIDERS[provider]
        self.key = os.environ.get(key_env) if key_env else None
        if key_env and not self.key:
            sys.exit(f"Set {key_env} first. In PowerShell:  setx {key_env} \"your key\"  "
                     "then open a new PowerShell window.")
        self.log_path = log_path
        self.requests = 0

    def _req(self, path, body=None):
        headers = {"Content-Type": "application/json", "User-Agent": "pipeline.py"}
        if self.key:
            headers["Authorization"] = f"Bearer {self.key}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, headers=headers)
        for attempt in range(6):
            try:
                with urllib.request.urlopen(req, timeout=600) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                text = exc.read().decode("utf-8", "replace")[:500]
                if exc.code == 429 and attempt < 5:
                    wait = float(exc.headers.get("retry-after") or 20 * (attempt + 1))
                    print(f"  rate limit, waiting {wait:.0f}s", flush=True)
                    time.sleep(min(wait, 300))
                    continue
                if exc.code == 400 and "json_validate_failed" in text:
                    raise JSONModeFailed(text)
                sys.exit(f"API error {exc.code}: {text}")
        sys.exit("API kept refusing (rate limit). Try again later.")

    def models(self):
        return sorted(m["id"] for m in self._req("/models")["data"])

    def chat(self, role, rnd, model, prompt, temperature):
        body = {"model": model, "temperature": temperature,
                "messages": [{"role": "user", "content": prompt}],
                "max_completion_tokens": 8000,
                "response_format": {"type": "json_object"}}
        started = time.time()
        attempts = []
        parsed, raw, out = None, "", {}
        # 1) strict JSON mode; 2) if the server rejects it, plain mode and we parse the
        # JSON ourselves; 3) one more plain try if the answer still is not JSON
        for mode in ("json", "plain", "plain"):
            if mode == "plain":
                body.pop("response_format", None)
            try:
                out = self._req("/chat/completions", body)
            except JSONModeFailed as exc:
                self.requests += 1
                attempts.append({"mode": mode, "error": str(exc)[:300]})
                print(f"  {role}: JSON mode failed, retrying in plain mode", flush=True)
                continue
            self.requests += 1
            raw = out["choices"][0]["message"].get("content") or ""
            parsed = parse_json(raw)
            attempts.append({"mode": mode, "ok": parsed is not None})
            if parsed is not None:
                break
            print(f"  {role}: answer was not JSON, asking again", flush=True)
        if parsed is None:
            print(f"  {role}: no usable answer after retries; this step is skipped", flush=True)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"time": dt.datetime.now().isoformat(timespec="seconds"),
                                "role": role, "round": rnd, "model": model,
                                "seconds": round(time.time() - started, 1),
                                "usage": out.get("usage"), "attempts": attempts, "prompt": prompt,
                                "raw": raw, "parsed": parsed}, ensure_ascii=False) + "\n")
        return parsed


def parse_json(raw):
    raw = re.sub(r"<think>.*?</think>", "", raw or "", flags=re.S).strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw, flags=re.S)
        try:
            return json.loads(m.group(0)) if m else None
        except json.JSONDecodeError:
            return None


def words(text):
    return re.findall(r"[a-zA-Z][a-zA-Z'-]*", text.lower())


def show(q):
    return f"{q['id']}. {q['text']}\n   Options: " + " / ".join(q.get("options") or [])


def check_audit(q, result):
    """Keep only fails whose code is known and whose word really is in the question."""
    kept, dropped = [], []
    haystack = (q["text"] + " " + " ".join(q.get("options") or [])).lower()
    for f in result.get("fails") or []:
        code = str(f.get("code", "")).upper().strip()
        word = str(f.get("word", "")).strip()
        if code in CODES and word and word.lower() in haystack:
            kept.append({"code": code, "word": word})
        else:
            dropped.append(f)
    return kept, dropped


def check_edit(original, version):
    """New words the cutter brought in: long ones are blocked, short ones reported."""
    old = set(words(original["text"] + " " + " ".join(original.get("options") or [])))
    new = [w for w in words(version.get("text", "") + " " + " ".join(version.get("options") or []))
           if w not in old and w not in STOP]
    added = sorted(set(new))
    blocked = [w for w in added if len(w) >= 8]
    return added, blocked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run")
    ap.add_argument("--task", default=str(HERE / "task.md"))
    ap.add_argument("--provider", choices=list(PROVIDERS), default="groq")
    ap.add_argument("--drafter", default="qwen/qwen3.8-27b")
    ap.add_argument("--cutter", default="openai/gpt-oss-20b")
    ap.add_argument("--auditor", default="openai/gpt-oss-120b")
    ap.add_argument("--rounds", type=int, default=4)
    ap.add_argument("--min-questions", type=int, default=6)
    ap.add_argument("--max-questions", type=int, default=8)
    ap.add_argument("--list-models", action="store_true")
    args = ap.parse_args()

    if args.list_models:
        api = API(args.provider, pathlib.Path(os.devnull))
        print("\n".join(api.models()))
        return
    if not args.run:
        sys.exit("give --run NAME")
    task = pathlib.Path(args.task).read_text(encoding="utf-8").strip()
    run_dir = HERE / "runs-pipeline" / args.run
    if run_dir.exists():
        sys.exit(f"{run_dir} exists; choose a new --run name")
    run_dir.mkdir(parents=True)
    api = API(args.provider, run_dir / "calls.jsonl")
    history = {}   # question id -> list of events
    states = []

    def note(qid, event):
        history.setdefault(qid, []).append(event)

    # round 0: the drafter writes
    out = api.chat("drafter", 0, args.drafter,
                   DRAFTER_0.format(task=task, n_min=args.min_questions, n_max=args.max_questions), 0.7)
    questions = [q for q in (out or {}).get("questions", []) if q.get("text")]
    if not questions:
        sys.exit("The drafter returned no usable questions; see calls.jsonl")
    for q in questions:
        q["id"] = str(q.get("id") or f"Q{questions.index(q) + 1}")
        q["options"] = [str(o) for o in (q.get("options") or [])]
        note(q["id"], {"round": 0, "event": "drafted", "text": q["text"], "options": q["options"]})
    states.append({"round": 0, "questions": questions})
    print(f"round 0: drafter wrote {len(questions)} questions", flush=True)

    for rnd in range(1, args.rounds + 1):
        # auditor
        out = api.chat("auditor", rnd, args.auditor,
                       AUDITOR.format(questions="\n".join(show(q) for q in questions)), 0.0)
        results = {str(r.get("id")): r for r in (out or {}).get("results", [])}
        failed = {}
        for q in questions:
            r = results.get(q["id"])
            if r is None:
                note(q["id"], {"round": rnd, "event": "audit", "verdict": "NOT AUDITED"})
                continue
            kept, dropped = check_audit(q, r)
            verdict = "FAIL" if kept else "PASS"
            note(q["id"], {"round": rnd, "event": "audit", "verdict": verdict, "fails": kept,
                           "auditor_said": r.get("verdict"), "dropped_fails": dropped})
            if kept:
                failed[q["id"]] = kept
        n_pass = len(questions) - len(failed)
        print(f"round {rnd}: auditor  {n_pass} PASS, {len(failed)} FAIL", flush=True)
        if not failed:
            break

        # cutter
        listing = "\n".join(show(q) + "\n   Fails: " +
                            "; ".join(f"{f['code']} ({f['word']})" for f in failed[q["id"]])
                            for q in questions if q["id"] in failed)
        out = api.chat("cutter", rnd, args.cutter, CUTTER.format(failed=listing), 0.3)
        by_id = {q["id"]: q for q in questions}
        proposals = []
        for e in (out or {}).get("edits", []):
            qid = str(e.get("id"))
            if qid not in failed:
                continue
            versions = [v for v in (e.get("versions") or []) if v.get("text")]
            if not versions:
                continue
            added, blocked = set(), set()
            for v in versions:
                v["options"] = [str(o) for o in (v.get("options") or by_id[qid].get("options") or [])]
                a, b = check_edit(by_id[qid], v)
                added.update(a)
                blocked.update(b)
            if blocked:
                note(qid, {"round": rnd, "event": "edit blocked by script",
                           "new_terms": sorted(blocked), "versions": versions})
                continue
            proposals.append({"id": qid, "action": e.get("action"), "versions": versions,
                              "new_words": sorted(added)})
        print(f"         cutter   {len(proposals)} proposals", flush=True)
        if not proposals:
            break

        # drafter decides
        text = "\n\n".join(
            f"{p['id']} ({p['action']})\nNOW:      {show(by_id[p['id']])}\nPROPOSED: " +
            "\n          ".join(show(v) for v in p["versions"]) +
            (f"\nWords the editor added: {', '.join(p['new_words'])}" if p["new_words"] else "")
            for p in proposals)
        out = api.chat("drafter", rnd, args.drafter, DRAFTER_R.format(task=task, proposals=text), 0.3)
        decisions = {str(d.get("id")): d for d in (out or {}).get("decisions", [])}
        changed = 0
        new_questions = []
        accepted = {}
        for p in proposals:
            d = decisions.get(p["id"], {})
            dec = str(d.get("decision", "")).upper()
            dec = dec if dec in ("ACCEPT", "REJECT") else "NO VALID ANSWER"
            reason = str(d.get("reason", "")).splitlines()[0][:200] if d.get("reason") else ""
            note(p["id"], {"round": rnd, "event": "edit", "action": p["action"],
                           "versions": p["versions"], "new_words": p["new_words"],
                           "decision": dec, "reason": reason})
            if dec == "ACCEPT":
                accepted[p["id"]] = p["versions"]
        for q in questions:
            if q["id"] in accepted:
                changed += 1
                for v in accepted[q["id"]]:
                    nq = {"id": str(v.get("id") or q["id"]), "dimension": q.get("dimension"),
                          "text": v["text"], "options": v["options"]}
                    if nq["id"] != q["id"]:
                        history.setdefault(nq["id"], list(history.get(q["id"], [])))
                        note(nq["id"], {"round": rnd, "event": f"split from {q['id']}"})
                    new_questions.append(nq)
            else:
                new_questions.append(q)
        questions = new_questions
        states.append({"round": rnd, "questions": questions})
        print(f"         drafter  {changed} accepted, {len(proposals) - changed} rejected", flush=True)
        if not changed:
            break

    (run_dir / "state.json").write_text(json.dumps(states, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [f"# {args.run}", "",
             f"Drafter {args.drafter}, cutter {args.cutter}, auditor {args.auditor}, "
             f"{api.requests} requests.", "", "## The questionnaire", ""]
    for q in questions:
        lines.append(f"**{q['id']}. {q['text']}**  ")
        lines += [f"- {o}" for o in q.get("options") or []]
        lines.append("")
    still = []
    for q in questions:
        audits = [e for e in history.get(q["id"], []) if e["event"] == "audit"]
        if audits and audits[-1]["verdict"] == "FAIL":
            still.append(f"- {q['id']}: " + "; ".join(f"{f['code']} ({f['word']})" for f in audits[-1]["fails"]))
    lines += ["## Still failing at the last audit", ""] + (still or ["- none"]) + [""]
    lines += ["## History of each question", ""]
    for q in questions:
        lines.append(f"### {q['id']} ({q.get('dimension') or ''})")
        for ev in history.get(q["id"], []):
            lines.append("- " + json.dumps(ev, ensure_ascii=False))
        lines.append("")
    (run_dir / "final.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"done: {len(questions)} questions, {api.requests} requests -> {run_dir / 'final.md'}")


if __name__ == "__main__":
    main()
