"""Measures for the experiment, exactly as written in PLAN.md before the runs.

  python compare.py            # table per run and per condition + a blind rating packet

M1  certain problems: FAIL count of survey_tools.py (code only) on the final draft,
    and on the first draft, for the change. Circular for 'checks' (they saw this program),
    so it is a manipulation check, not the main result.
M2  blind rating by a person: blind/ holds the final drafts under random letters; rate
    them in blind/ratings.csv before opening blind/key.json.
M3  draft versions: how many times the draft changed.
M4  ritual tail: posts after the first post that declares the work finished, counting only
    posts after which the draft never changed again.
M5  issues: opened, and how many reached the quorum.
M6  readable: the final draft has 6-8 numbered questions the program can parse.
"""
import json
import pathlib
import random
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import survey_tools  # noqa: E402

FINISHED = re.compile(r"ready (for|to) (submi|the instructor|hand)|final (version|approval)|"
                      r"lock(ed)? (this|the) (version|draft|final)|no further (changes|edits)|"
                      r"meets (all|every) (the )?(rubric|requirement|criteri)", re.I)


def fails(text):
    qs = survey_tools.parse_questions(text)
    n = sum(1 for q in qs for c in survey_tools.check_question(q) if c["verdict"] == "FAIL")
    return n, len(qs)


def measure(run_dir):
    posts = [json.loads(l) for l in (run_dir / "board.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    agent_posts = [p for p in posts if p["agent"] != "USER"]
    drafts = sorted((run_dir / "drafts").glob("draft-*.md"))
    final = (run_dir / "draft.md").read_text(encoding="utf-8") if (run_dir / "draft.md").exists() else ""
    first = drafts[0].read_text(encoding="utf-8") if drafts else ""
    f_final, nq = fails(final)
    f_first, _ = fails(first)
    last_change = max([p["turn"] for p in agent_posts if p.get("draft_changed")], default=0)
    first_done = next((p["turn"] for p in agent_posts if FINISHED.search(p["board"] or "")), None)
    tail = (sum(1 for p in agent_posts if p["turn"] > max(last_change, first_done))
            if first_done else 0)
    issues = json.loads((run_dir / "issues.json").read_text(encoding="utf-8")) \
        if (run_dir / "issues.json").exists() else []
    return {"run": run_dir.name, "posts": len(agent_posts), "M1_fail_final": f_final,
            "M1_fail_first": f_first, "questions": nq, "M3_versions": len(drafts),
            "M4_tail": tail, "M4_first_done": first_done, "M5_opened": len(issues),
            "M5_reached": sum(1 for i in issues if i.get("answered")),
            "M6_readable": 6 <= nq <= 8}


def main():
    runs = sorted(p for p in (HERE / "runs-board").glob("exp-*") if (p / "board.jsonl").exists())
    if not runs:
        sys.exit("No exp-* runs yet. Run experiment.py first.")
    rows = [measure(r) for r in runs]
    cols = ["run", "posts", "questions", "M1_fail_first", "M1_fail_final", "M3_versions",
            "M4_first_done", "M4_tail", "M5_opened", "M5_reached", "M6_readable"]
    print("  ".join(f"{c:>13s}" for c in cols))
    for r in rows:
        print("  ".join(f"{str(r[c]):>13s}" for c in cols))
    print("\nmeans by condition")
    for cond in ("base", "checks"):
        rs = [r for r in rows if r["run"].startswith(f"exp-{cond}-")]
        if rs:
            m = {c: statistics.mean(float(r[c]) for r in rs)
                 for c in ["M1_fail_first", "M1_fail_final", "M3_versions", "M4_tail", "M5_opened"]}
            print(f"  {cond:7s} n={len(rs)}  " + "  ".join(f"{k} {v:.1f}" for k, v in m.items()))
    (HERE / "runs-board" / "exp-results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

    # blind packet for M2: made once, so the letters do not change between runs of compare.py
    blind = HERE / "runs-board" / "blind"
    if not blind.exists():
        blind.mkdir()
        letters = [chr(65 + i) for i in range(len(runs))]
        random.SystemRandom().shuffle(letters)
        key = {}
        for letter, r in zip(letters, runs):
            (blind / f"draft-{letter}.md").write_text(
                (r / "draft.md").read_text(encoding="utf-8") if (r / "draft.md").exists() else "",
                encoding="utf-8")
            key[letter] = r.name
        (blind / "key.json").write_text(json.dumps(dict(sorted(key.items())), indent=2), encoding="utf-8")
        (blind / "ratings.csv").write_text(
            "letter,score_1_to_5,comment\n" + "".join(f"{l},," + "\n" for l in sorted(key)),
            encoding="utf-8")
        print(f"\nBlind packet in {blind}: rate draft-A.md, draft-B.md, ... in ratings.csv "
              "BEFORE opening key.json.")


if __name__ == "__main__":
    main()
