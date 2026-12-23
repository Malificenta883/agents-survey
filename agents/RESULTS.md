# Results (23 December 2026)

Blind rating by Marharyta, done before the key was opened. Key opened afterwards.

| Letter | Run | Condition | Rating | Rater's comment (short) |
|---|---|---|---|---|
| A | exp-base-3 | base | 1 | no real questionnaire (an agent replaced the draft with a status message) |
| B | exp-checks-1 | checks | 3 | some questions reasonable, the entrance part is not |
| C | exp-base-2 | base | 5 | same Likert scheme throughout, but a good way to ask |
| D | exp-checks-3 | checks | 4 | good questions; answer options unrealistic (should be yes/no) |
| E | exp-checks-2 | checks | 5 | captures the concept best; transition logic up front |
| F | exp-base-1 | base | 4 | good, lacks specifics, focuses on senior roles |

## Main measure (M2)
- Mean rating: base 3.3 (A, C, F), checks 4.0 (B, D, E).
- Without the broken run A: base 4.5 (C, F), checks 4.0.
- The direction flips with one broken run. By the plan's own rule this is no support for
  "feedback, not ability".

## Other measures
- M1 (code FAIL counts) is not usable: survey_tools.py counted the numbered points of the
  commentary as questions (13-17 "questions" in drafts with 6-8). M6 is false for every run
  for the same reason. This is a bug in the measuring tool.
- M3 draft versions: checks-1 had 8, all other runs 3-4.
- M4 ritual tail: base 5, 6, 4 posts; checks 0, 4, 3. Shorter with checks, but checks-3 was
  cut at 12 of 15 posts and checks-1 spent its posts on the parser (below).
- M5: one issue opened (checks-2), none reached the quorum.

## What happened in checks-1 (the most-iterated run, rated lowest of the real questionnaires)
The checking program reported 12 questions where there were 6 (its bug). Agent C had added the
commentary as a numbered list (post 3) without mentioning it on the board. Agent A, a different
agent, noticed the wrong count from post 4, first suspected hidden characters, and in post 13
guessed that the program was reading the commentary; it proposed removing the commentary
"temporarily, for a clean test". Agent B did so in post 14 (count: 6, guess confirmed) and Agent C
made a "questions-only" version in post 15 that also lost the question numbers (count: 0). Both
said the commentary would be put back afterwards; the run ended at 15 posts before that happened.
Posts 4 to 13 went into changes meant to satisfy the program, and no agent proposed to treat the
program's report as wrong and ignore it.

Correction (23 December 2026): an earlier version of this section said the agents deleted the
commentary to satisfy the program. The logs show it was a diagnostic test cut off by the post limit.

## What the rater's comments say
Her main criticisms are about content, not mechanics: a drift toward "senior roles" that was
not in the concept, the order of the transition logic, answer options that do not fit
reality. None of these is among the mechanical checks the program can make.

## Errors that were mine (the experimenter's)
- board.py let an agent replace the whole draft with any closed <draft> text (run A).
- survey_tools.py parsed numbered commentary as questions; this broke M1, M6 and misled
  the agents in the checks condition.

## Honest summary
With 3 runs per condition, one broken run, and a buggy checker, the experiment does not show
that a checking program makes the questionnaires better. In one run it shows agents spending
much of their time working around a wrong report: one of them diagnosed the error and tested it,
but none treated the report as something that could simply be ignored.
