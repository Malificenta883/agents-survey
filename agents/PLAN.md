# Plan: does a checking program change how agents work on a questionnaire?

Written on 21 December 2026, before any experiment run. Changes after this point are
added at the end with a date, not edited in.

## Question
In the free-board runs (cloud-1, cloud-2) three agents agreed quickly, declared the
questionnaire finished, and then repeated that it was finished. Clear errors stayed in
(an event asked on an agree/disagree scale, no time frame, things the respondent
cannot know). Idea: they lack feedback from outside, not ability. Test: give them a
program that checks the draft against the course's eight rules.

## Design
- Task: task.md (the course assignment and the concept), unchanged.
- Agents: Agent A qwen/qwen3.8-27b, Agent B openai/gpt-oss-20b, Agent C openai/gpt-oss-120b
  (Groq free tier), one model per agent.
- Same in both conditions: honest pauses (--pause-style idle), nobody answers issues
  (--no-user), 15 posts per run, the last 6 board posts visible, temperature 0.8.
- Conditions: base (no program) and checks (every agent sees survey_tools.py's report
  on the current draft, code checks only).
- 3 repeats per condition; repeat r uses pause seed r in both conditions; runs go in
  pairs base-r, checks-r.
- Script versions are frozen for the series; run.json stores their fingerprints.

## Measures (computed by compare.py)
- M1 FAIL count of the code checks on the final draft, and on the first draft.
  For 'checks' this is circular (the agents saw this program): read it as "did they
  use the feedback", not as "is the questionnaire better".
- M2 Main measure: Marharyta's blind rating (1-5) of the six final drafts, under random
  letters, before opening the key.
- M3 Number of draft versions.
- M4 Ritual tail: posts after the first "finished" declaration, after which the draft
  never changed again.
- M5 Issues opened, and issues that reached the quorum.
- M6 The final draft has 6-8 numbered questions the program can read.

## What would count as an answer
- Support for "feedback, not ability": checks has a lower M1 than base AND is rated
  higher in M2, with a shorter M4.
- Against: no difference in M2, or agents in checks argue the FAILs away or ignore them.
- With 3 runs per condition this can show a direction, not prove an effect.

## Known limits
- One task, one set of models, 15 posts.
- The code checks catch mechanical errors only (time frame, scale fit, ranges,
  negation on an agree scale); judgment questions stay with the agents and the rater.
- The free tier's daily token limit may stop a run; runs continue where they stopped.

## Added 21 December 2026, after the runs, before the blind rating
- exp-checks-3 stopped at 12 of 15 posts (daily limit). It is rated as it is.
- Rating rule, fixed before rating: rate only the questions and their answer options
  (as a respondent would see them), not the commentary, headings or formatting.
  A final draft that holds no questionnaire at all gets 1 and the comment "no questionnaire".
- Known flaw found in the logs: an agent can replace the whole draft with a text that is not
  a questionnaire (closing </draft> present, so the truncation guard does not stop it).
  board.py does not check the content of a new draft. Fix only after the rating, so this
  series stays on one script version.
