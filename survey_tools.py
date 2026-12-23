"""Eight checks for every survey question (from the course slide), as tools.

  1 Vague or unfamiliar words      understand          code finds candidates, model confirms
  2 Two questions in one           understand, report  code finds "and"/"or", model confirms
  3 Loaded or leading              judge, report       code word list, model confirms
  4 Negations                      understand          code
  5 Hidden assumptions             understand, report  model (code gives hints)
  6 No time frame, or wrong one    remember            code
  7 Asking what people cannot know remember, judge     model (code gives hints)
  8 Answers that do not fit        answer options      code (scale order, balance, fit,
                                                       numeric ranges), model for word lists

Each check returns PASS, FAIL (with the word that causes it) or FLAG (code saw a
possible problem; with no model, a human should look). With a model, every FAIL from
the model must name a word that really is in the question, otherwise it is dropped.

Use from the command line:
  python survey_tools.py draft.md                       # code checks only, no model
  python survey_tools.py draft.md --provider groq       # + model for the judgment calls
  python survey_tools.py questions.json --json          # machine-readable output

  The input is either JSON ([{"id": "Q1", "text": "...", "options": ["...", ...]}]) or a
  markdown draft with numbered questions and their options on the following lines.

Use from Python (for example as an agent's tool):
  from survey_tools import check_question
  results = check_question({"id": "Q1", "text": "...", "options": [...]})
"""
import argparse
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

STAGE = {1: "understand", 2: "understand · report", 3: "judge · report", 4: "understand",
         5: "understand · report", 6: "remember", 7: "remember · judge", 8: "answer options"}
NAME = {1: "Vague or unfamiliar words", 2: "Two questions in one", 3: "Loaded or leading",
        4: "Negations", 5: "Hidden assumptions", 6: "No time frame, or the wrong one",
        7: "Asking what people cannot know", 8: "Answers that do not fit"}

# ---------------------------------------------------------------- word lists (editable)
VAGUE = ["often", "regularly", "frequently", "recently", "usually", "many", "few", "several",
         "some", "most", "significant", "adequate", "fair", "support", "career mobility",
         "mobility", "structural", "high-salary", "high salary", "high-level", "prestigious",
         "professional network", "information asymmetry", "algorithmic", "stem", "non-stem",
         "technical", "computational", "gatekeeping", "observable", "mainstream"]
LOADED = ["systematically", "unfair", "unfairly", "discriminat", "excluded", "exclude",
          "bias", "biased", "denied", "deprived", "privilege", "victim", "struggle",
          "explicitly designed", "deliberately", "obviously", "clearly", "of course",
          "don't you", "wouldn't you", "isn't it", "most people", "experts", "should"]
NEGATIONS = [r"\bnot\b", r"\bno\b", r"\bnever\b", r"n't\b", r"\bwithout\b", r"\black\w*",
             r"\bnone\b", r"\bnor\b", r"\bdis(agree|like|satisf|approv)\w*",
             r"\bun(able|aware|clear|fair|happy|likely|successful|safe|willing|known|usual|"
             r"common|important|necessary|available|acceptable|qualified|employed)\b",
             r"\bin(adequate|accessible|eligible|sufficient|correct)\b"]
ASSUMPTION_HINTS = [r"\byour (employer|manager|university|degree|network|partner|children)",
                    r"\bwhen you\b", r"\bbecause\b", r"\bagain\b", r"\bstill\b", r"\bstop(ped)?\b",
                    r"\bwhy\b", r"\bthe (programme|program|support|service)s?\b"]
UNKNOWABLE_HINTS = [r"\balgorithm", r"\bplatform", r"\brank", r"\bscreen\w*", r"\bfilter\w*",
                    r"\bcompared (to|with)\b", r"\bthe same (number|amount)\b", r"\bother (women|people|candidates)",
                    r"\bemployers (in|give|prefer|think)", r"\bbefore a human\b", r"\bdesigned to\b",
                    r"\bmost\b", r"\bon average\b", r"\bmedian\b"]

# scale labels and their position (1 = lowest .. 5 = highest)
SCALES = {
    "agreement": {"strongly disagree": 1, "somewhat disagree": 2, "disagree": 2, "tend to disagree": 2,
                  "neither agree nor disagree": 3, "neutral": 3, "tend to agree": 4,
                  "somewhat agree": 4, "agree": 4, "strongly agree": 5},
    "frequency": {"never": 1, "rarely": 2, "seldom": 2, "sometimes": 3, "occasionally": 3,
                  "often": 4, "very often": 4.5, "always": 5},
    "fairness": {"very unfair": 1, "somewhat unfair": 2, "unfair": 2, "neutral": 3,
                 "neither fair nor unfair": 3, "somewhat fair": 4, "fair": 4, "very fair": 5},
    "confidence": {"not confident at all": 1, "not at all confident": 1, "slightly confident": 2,
                   "somewhat confident": 3, "moderately confident": 3, "very confident": 4,
                   "extremely confident": 5},
    "comparison": {"significantly lower": 1, "much lower": 1, "slightly lower": 2, "lower": 2,
                   "about the same": 3, "the same": 3, "slightly higher": 4, "higher": 4,
                   "significantly higher": 5, "much higher": 5},
}
NON_SUBSTANTIVE = ["don't know", "do not know", "not applicable", "n/a", "prefer not",
                   "no opinion", "can't say", "cannot say"]


def norm(text):
    """Curly quotes and dashes to plain ones, so word lists match."""
    return (text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"')
            .replace("\u201d", '"').replace("\u2011", "-").replace("\u2010", "-"))


def has(text, word):
    return re.search(r"(?<![a-z])" + re.escape(word), text.lower()) is not None


def result(n, verdict, word="", why=""):
    return {"check": n, "name": NAME[n], "stage": STAGE[n], "verdict": verdict,
            "word": word, "why": why}


# ---------------------------------------------------------------- the eight checks (code)
def check_vague(q):
    hits = [w for w in VAGUE if has(q["text"], w)]
    if hits:
        return result(1, "FLAG", hits[0], "may be read differently: " + ", ".join(hits))
    return result(1, "PASS")


def check_two_in_one(q):
    m = re.search(r"\b(and|or)\b|/", q["text"].lower())
    if m:
        return result(2, "FLAG", m.group(0), "joins two things; check if one could be yes and the other no")
    return result(2, "PASS")


def check_loaded(q):
    hits = [w for w in LOADED if has(q["text"], w)]
    if hits:
        return result(3, "FLAG", hits[0], "evaluative or leading wording: " + ", ".join(hits))
    if scale_of(q)[0] == "agreement" and not q["text"].strip().endswith("?"):
        return result(3, "FLAG", "", "a statement to agree with: invites agreement (acquiescence)")
    return result(3, "PASS")


def check_negations(q):
    found = [m.group(0) for pat in NEGATIONS for m in re.finditer(pat, q["text"].lower())]
    if not found:
        return result(4, "PASS")
    if scale_of(q)[0] == "agreement":
        return result(4, "FAIL", found[0], "negative statement on an agree/disagree scale: "
                      "'disagree' becomes a double negative")
    if len(found) >= 2:
        return result(4, "FAIL", found[0], "two negations: " + ", ".join(found))
    return result(4, "FLAG", found[0], "one negation; check what a 'no' answer means")


def check_assumptions(q):
    hits = [m.group(0) for pat in ASSUMPTION_HINTS for m in re.finditer(pat, q["text"].lower())]
    if hits:
        return result(5, "FLAG", hits[0], "may take something for granted: " + ", ".join(hits))
    return result(5, "CHECK", "", "only a reader (or the model) can judge this")


BEHAVIOUR = re.compile(r"\b(how often|how many times|how frequently|have you (ever )?\w+ed|"
                       r"did you|i have been|i have \w+ed|i was|i am frequently|i receive|in the (past|last))\b")
PERIOD = re.compile(r"\b(in the )?(past|last)\s+((\d+|one|two|three|six|twelve|few)\s+)?"
                    r"(day|week|month|year)s?\b|\bsince\b|\bin (19|20)\d\d\b|\bthis (week|month|year)\b")


def check_time_frame(q):
    text = q["text"].lower()
    behaviour = BEHAVIOUR.search(text) or scale_of(q)[0] == "frequency"
    period = PERIOD.search(text)
    if re.search(r"\brecent(ly)?\b", text) and not period:
        return result(6, "FAIL", "recent", "vague period: 'recent' means different spans to different people")
    if behaviour and not period:
        word = behaviour.group(0) if hasattr(behaviour, "group") else "how often"
        if re.search(r"\bever\b", text):
            return result(6, "FLAG", "ever", "no period: 'ever' asks for a whole life of memory")
        return result(6, "FAIL", word, "asks about behaviour or events without a period")
    if period and re.search(r"\b(\d+|two|three|five|ten)\s+years\b", period.group(0)) and \
            scale_of(q)[0] == "frequency":
        return result(6, "FLAG", period.group(0), "long period for counting how often: hard to remember")
    return result(6, "PASS")


def check_unknowable(q):
    hits = [m.group(0) for pat in UNKNOWABLE_HINTS for m in re.finditer(pat, q["text"].lower())]
    if hits:
        return result(7, "FLAG", hits[0], "may ask what the respondent cannot see: " + ", ".join(hits))
    return result(7, "CHECK", "", "only a reader (or the model) can judge this")


def scale_of(q):
    """Which known scale the options use, and the position of each option."""
    opts = [norm(o).lower().strip(" .") for o in q.get("options") or []]
    best, ranks = None, []
    for name, labels in SCALES.items():
        r = []
        for o in opts:
            if any(n in o for n in NON_SUBSTANTIVE):
                r.append("skip")
                continue
            # take the longest label first and cut it out, so "disagree" is not also "agree"
            hit, rest = [], " " + o + " "
            for l in sorted(labels, key=len, reverse=True):
                if re.search(r"(?<![a-z])" + re.escape(l) + r"(?![a-z])", rest):
                    hit.append(labels[l])
                    rest = re.sub(r"(?<![a-z])" + re.escape(l) + r"(?![a-z])", " ", rest)
            # an option that matches two different points holds two answers
            r.append(hit if hit else None)
        known = sum(1 for x in r if x not in (None, "skip"))
        if known >= max(2, len([x for x in r if x != "skip"]) - 0) and known > len(ranks):
            best, ranks = name, r
    return best, ranks


NUMBER_RANGE = re.compile(r"(\d+)\s*(?:-|–|to)\s*(\d+)|(?:less than|under|fewer than)\s*(\d+)|"
                          r"(?:(\d+)\s*(?:or more|\+|and more|or over|and over)|"
                          r"(?:over|more than|above)\s*(\d+))|^\s*(\d+)\s*$")


def check_answers(q):
    opts = q.get("options") or []
    if not opts:
        return result(8, "FAIL", "", "no answer options given")
    low = [o.lower().strip() for o in opts]
    if len(set(low)) < len(low):
        return result(8, "FAIL", opts[0], "the same option appears twice")
    name, ranks = scale_of(q)
    text = q["text"].lower()
    if name:
        pts = [r for r in ranks if r not in (None, "skip")]
        for o, r in zip(opts, ranks):
            if isinstance(r, list) and len(set(r)) > 1 and not any(
                    a in o.lower() for a in ["somewhat", "slightly", "strongly", "very", "extremely", "not"]):
                return result(8, "FAIL", o, "one option holds two scale points")
        firsts = [p[0] for p in pts]
        if not (all(a < b for a, b in zip(firsts, firsts[1:])) or all(a > b for a, b in zip(firsts, firsts[1:]))):
            bad = next(o for o, r in zip(opts, ranks) if isinstance(r, list))
            return result(8, "FAIL", bad, f"{name} options are not in order: " + " / ".join(opts))
        below = sum(1 for p in firsts if p < 3)
        above = sum(1 for p in firsts if p > 3)
        bipolar = name in ("agreement", "fairness", "comparison")  # frequency, confidence: one-sided
        if bipolar and below != above:
            return result(8, "FAIL", opts[0], f"unbalanced {name} scale: {below} below the middle, {above} above")
        if name == "agreement" and (re.search(r"\b(how often|how many)\b", text) or
                                    re.search(r"\b(i have been|i have \w+ed|i was|frequently)\b", text)):
            return result(8, "FAIL", "agree", "an event or a frequency asked on an agree/disagree scale")
        if name == "frequency" and re.search(r"\b(do you agree|to what extent)\b", text):
            return result(8, "FAIL", "how often", "an opinion asked on a frequency scale")
        return result(8, "PASS")
    # numeric ranges: overlaps and gaps
    spans = []
    for o in opts:
        m = NUMBER_RANGE.search(o.lower())
        if not m:
            continue
        a, b, lt, ge, gt, single = m.groups()
        if a:
            spans.append((int(a), int(b), o))
        elif lt:
            spans.append((-10**9, int(lt) - 1, o))
        elif ge:
            spans.append((int(ge), 10**9, o))
        elif gt:
            spans.append((int(gt) + 1, 10**9, o))
        elif single:
            spans.append((int(single), int(single), o))
    if len(spans) >= 2:
        spans.sort()
        for (a1, b1, o1), (a2, b2, o2) in zip(spans, spans[1:]):
            if a2 <= b1:
                return result(8, "FAIL", o2, f"'{o1}' and '{o2}' overlap: some people fit two boxes")
            if a2 > b1 + 1:
                return result(8, "FAIL", o2, f"gap between '{o1}' and '{o2}': some people fit no box")
        return result(8, "PASS")
    if not any(w in " ".join(low) for w in ["other", "none", "don't know", "not applicable", "no,"]):
        return result(8, "FLAG", opts[-1], "a list of answers with no 'other' or 'none': "
                      "is there a box for everyone?")
    return result(8, "CHECK", "", "word options: only a reader (or the model) can judge them all")


CODE_CHECKS = [check_vague, check_two_in_one, check_loaded, check_negations,
               check_assumptions, check_time_frame, check_unknowable, check_answers]

# ---------------------------------------------------------------- the model's part
MODEL_QUESTION = {
    1: "Would two different people read the word or phrase '{word}' in this question the same way?",
    2: "Could someone want to say yes to one part of this question and no to the other part?",
    3: "Does this question hint which answer is right or respectable?",
    4: "If someone answers 'no' (or 'disagree'), is it unclear what exactly they have said?",
    5: "Does this question take for granted something that is not true for everyone it is asked to?",
    7: "Is this asking something the respondent cannot actually know from her own experience?",
    8: "Is there an answer option for every possible respondent, and exactly one for each?",
}


def ask_model(provider, model, q, n, word):
    base, env = {"groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
                 "ollama": ("http://127.0.0.1:11434/v1", None)}[provider]
    key = os.environ.get(env) if env else None
    ask = MODEL_QUESTION[n].format(word=word)
    yes_is_bad = n != 8
    prompt = (f"Survey question:\n{q['text']}\nAnswer options: " + " / ".join(q.get("options") or []) +
              f"\n\n{ask}\nReply with JSON only: {{\"answer\": \"YES\" or \"NO\", "
              "\"word\": \"the exact word or short phrase from the question or options that causes the "
              "problem, or empty\", \"why\": \"one short sentence\"}}")
    body = {"model": model, "temperature": 0, "max_completion_tokens": 600,
            "messages": [{"role": "user", "content": prompt}]}
    if "gpt-oss" in model:
        body["reasoning_effort"] = "low"
    headers = {"Content-Type": "application/json", "User-Agent": "survey_tools.py"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    for attempt in range(6):
        req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                raw = json.loads(resp.read())["choices"][0]["message"].get("content") or ""
            break
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                time.sleep(float(exc.headers.get("retry-after") or 15))
                continue
            return None
    else:
        return None
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S)
    m = re.search(r"\{.*\}", raw, flags=re.S)
    try:
        out = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        return None
    answer = str(out.get("answer", "")).upper()
    bad = (answer == "YES") if yes_is_bad else (answer == "NO")
    return {"bad": bad, "word": str(out.get("word", "")).strip(), "why": str(out.get("why", "")).strip()}


def check_question(q, provider=None, model=None):
    """All eight checks for one question. With a provider, FLAG and CHECK go to the model."""
    q = {**q, "text": norm(q["text"]), "options": [norm(o) for o in q.get("options") or []]}
    out = []
    for n, fn in enumerate(CODE_CHECKS, start=1):
        r = fn(q)
        if provider and r["verdict"] in ("FLAG", "CHECK") and n in MODEL_QUESTION:
            m = ask_model(provider, model, q, n, r["word"])
            if m is not None:
                haystack = (q["text"] + " " + " ".join(q.get("options") or [])).lower()
                if m["bad"] and m["word"] and m["word"].lower() in haystack:
                    r = result(n, "FAIL", m["word"], "model: " + m["why"])
                elif m["bad"]:
                    r = result(n, r["verdict"], r["word"], r["why"] + " | model said yes but named "
                               f"no word from the question ('{m['word']}'), so not counted")
                else:
                    r = result(n, "PASS", "", "model: " + m["why"])
                r["by"] = "model"
        out.append(r)
    return out


# ---------------------------------------------------------------- reading a draft
def read_questions(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    if str(path).lower().endswith(".json"):
        data = json.loads(text)
        return data["questions"] if isinstance(data, dict) else data
    return parse_questions(text)


def report_for_agents(text):
    """A short report on a markdown draft, code checks only: what agents see as a tool."""
    qs = parse_questions(text)
    if not qs:
        return ("No numbered questions found. Write each question as '1. question text' with "
                "every answer option on its own line starting with '- '.")
    lines = []
    for q in qs:
        bad = [c for c in check_question(q) if c["verdict"] in ("FAIL", "FLAG")]
        if not bad:
            lines.append(f"{q['id']}: no problems found by the program")
            continue
        for c in bad:
            lines.append(f"{q['id']}: {c['verdict']} {c['check']} {c['name']}"
                         + (f" '{c['word']}'" if c["word"] else "") + f" - {c['why']}")
    fails = sum(l.split(": ", 1)[1].startswith("FAIL") for l in lines if ": " in l)
    return (f"{len(qs)} questions found; {fails} FAIL (certain problems) and the rest are "
            "FLAG (suspicions a person should judge).\n" + "\n".join(lines))


def parse_questions(text):
    questions, cur = [], None
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^\**(?:Q)?(\d+[a-z]?)[.)]\**\s+(.*)", s)
        if m:
            body = re.sub(r"\*\*[^*]+\*\*\s*[–-]\s*", "", m.group(2))  # drop a bold label "**X** –"
            cur = {"id": f"Q{m.group(1)}", "text": body.replace("**", "").strip(), "options": []}
            questions.append(cur)
            continue
        if cur and re.match(r"^[-*•]\s+", s):
            item = re.sub(r"^[-*•]\s+", "", s)
            parts = re.split(r"\s+[–/]\s+|\s+-\s+", item)
            cur["options"] += [p.strip() for p in parts if p.strip()]
        elif cur and not s:
            continue
        elif cur and s.startswith(("**", "#", "---")):
            cur = None
    return questions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="a .json list of questions or a markdown draft")
    ap.add_argument("--provider", choices=["groq", "ollama"])
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.provider == "ollama" and args.model.startswith("openai/"):
        args.model = "qwen2.5:7b"
    questions = read_questions(args.path)
    if not questions:
        sys.exit("No questions found. Use JSON, or number the questions '1.' with options on '-' lines.")
    report = [{"id": q["id"], "text": q["text"], "options": q.get("options", []),
               "checks": check_question(q, args.provider, args.model)} for q in questions]
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return
    mark = {"PASS": "  ok ", "FAIL": " FAIL", "FLAG": " flag", "CHECK": "  ?  "}
    for r in report:
        print(f"\n{r['id']}. {r['text']}\n    options: " + " / ".join(r["options"]))
        for c in r["checks"]:
            if c["verdict"] == "PASS":
                continue
            print(f"  {mark[c['verdict']]} {c['check']} {c['name']:32s}"
                  + (f" '{c['word']}'" if c["word"] else "") + f" - {c['why']}")
    tot = {v: sum(c["verdict"] == v for r in report for c in r["checks"]) for v in mark}
    print(f"\n{len(report)} questions: {tot['FAIL']} FAIL, {tot['FLAG']} flag (code suspects), "
          f"{tot['CHECK']} ? (needs a reader or --provider), {tot['PASS']} ok")


if __name__ == "__main__":
    main()
