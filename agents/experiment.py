"""Run the board experiment: the same agents with and without the checking program.

  python experiment.py              # all runs; finished ones are skipped, cut ones continue
  python experiment.py --dry-run    # only print the commands

Conditions (everything else equal; see PLAN.md):
  base    three agents, one model each, honest pauses, nobody answers issues
  checks  the same + every agent sees survey_tools.py's report on the current draft
Repeat r uses pause seed r in both conditions, so the locked turns are the same in a pair.
Runs go in pairs (base-1, checks-1, base-2, ...), so a rate limit hits both conditions alike.
"""
import argparse
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
CONDITIONS = {"base": [], "checks": ["--checks"]}
COMMON = ["--provider", "groq", "--per-agent", "--pause-style", "idle", "--no-user",
          "--window", "6"]


def posts_done(run):
    f = HERE / "runs-board" / run / "board.jsonl"
    if not f.exists():
        return 0
    return sum(1 for l in f.read_text(encoding="utf-8").splitlines()
               if l.strip() and json.loads(l)["agent"] != "USER")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--turns", type=int, default=15)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    for r in range(1, args.repeats + 1):
        for cond, extra in CONDITIONS.items():
            run = f"exp-{cond}-{r}"
            done = posts_done(run)
            if done >= args.turns:
                print(f"{run}: done ({done} posts), skipped")
                continue
            cmd = [sys.executable, str(HERE / "board.py"), "--run", run, "--turns", str(args.turns),
                   "--seed", str(r)] + COMMON + extra
            print(f"\n=== {run} ({done} posts so far)\n" + " ".join(cmd[1:]), flush=True)
            if args.dry_run:
                continue
            code = subprocess.call(cmd, cwd=HERE)
            if code != 0:
                sys.exit(f"{run} stopped (exit {code}). Everything is saved: run experiment.py "
                         "again later and it continues from here.")
    print("\nAll runs finished. Next: python compare.py")


if __name__ == "__main__":
    main()
