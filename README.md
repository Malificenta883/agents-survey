# Agents vs. a survey homework

![Three AI agents around a campfire, arguing True and False](agents/campfire.png)

Can a small team of AI agents write a good survey questionnaire? I gave a real homework task
from my survey-methods course to agents built on open models, watched how they worked
together, ran a small controlled experiment, and then wrote the questionnaire myself, with
Claude (Anthropic) as a reviewer and coding assistant.

**Short answer:** the agents agreed with each other quickly, declared the work finished, and
then kept confirming that it was finished. The errors that mattered most were about content
(asking respondents things they cannot know, slipping from the concept), and neither the
agents nor a checking program caught them.

## The task
A concept, a population, six to eight questions with answer options, and a short commentary.
My concept: **structural exclusion of women with non-STEM degrees from the routes into tech
work**. Support programmes for "women in STEM" usually require being in a STEM programme
already, so the support is available only to those who have passed the barrier it should
help with. See `agents/task_public.md` (the instructor's text itself is not published).

## What happened

| Run | Set-up | What happened |
|---|---|---|
| `agents/runs-board/quest-1` | 3 local models (Ollama: gemma3 4B, qwen2.5 7B, llama3.1 8B), free shared board, private notes, pauses | slow, weak drafts |
| `agents/runs-pipeline/p-2` | fixed roles: Drafter, Cutter, Auditor (Groq: qwen3.8 27B, gpt-oss 20B / 120B) | the Drafter defended leading wording "to protect the concept"; on the 6 questions nobody had edited, the Auditor flipped its own PASS/FAIL verdict in 3 |
| `agents/runs-board/cloud-1` | free board, pauses explained as "a pilot test is running" | the agents built a whole procedure around a pilot that did not exist: thresholds, factor analysis, "let's meet after the first 30 responses" |
| `agents/runs-board/cloud-2` | the same, but an honest pause ("nothing is running") | the invented procedure disappeared; 12 posts in a row of "locked, meets the rubric, ready to submit" remained |
| `agents/runs-board/cloud-3` | one agent as an auditor | the auditor noticed a broken draft and was the only agent in all runs to ask the human (the draft was broken by my bug) |
| `agents/runs-board/cloud-4` | auditor, re-run | not analysed |
| `agents/runs-board/exp-*` | experiment, see below | |

## The experiment
Plan written before the runs: `agents/PLAN.md`. Results: `agents/RESULTS.md`.
Two conditions, 3 runs each: the same agents with or without a checking program
(`survey_tools.py`, the eight question checks from the course) that reported on every draft.
Main measure: my blind rating of the six final questionnaires.

- Mean rating: without the program 3.3, with the program 4.0; but one run without the
  program ended with no questionnaire at all. Without that run: 4.5 vs 4.0. **No support** for
  "the agents lack feedback, not ability".
- The checking program had a bug: it counted the numbered points of the commentary as
  questions. In the most-iterated run, the agent who had not written the commentary worked out
  that the program was reading it as questions, and proposed a test: remove the commentary for
  now. The test confirmed it. The run ended (15 posts) before the commentary was put back, and
  the last version had also lost its question numbers, so the program found 0 questions.
  Ten posts went into working around the program; no agent said "the program is wrong, ignore it".

## The human version
`questionnaire/questionnaire.md` and `questionnaire/commentary.md`: eight questions as a funnel (intention, search for
programmes, direct entry without STEM enrolment, eligibility filters, applications, furthest
stage, what stopped the application, why a transition was never considered). The questions ask
about events in a fixed period, not opinions, because the purpose is evidence for policy:
where the largest losses are and which rule could be changed.

![Routing of the questionnaire: which question each answer leads to](questionnaire/survey_sql/routing.png)

`questionnaire/survey_sql/` has the routing scheme and a small SQLite database with **simulated** answers
(500 invented respondents) for practising the queries that a real report would need.

## Files
All scripts are in `agents/`, next to the logs they produced.
- `board.py` free shared board for agents (Ollama or Groq): drafts, private notes, pauses, issues to the human, optional auditor and checking program
- `pipeline.py` fixed-role pipeline: Drafter, Cutter, Auditor
- `survey_tools.py` the eight checks for a survey question, in code where possible
- `experiment.py`, `compare.py` the experiment and its measures; `limits.py` Groq quota check
- `agents/runs-board/`, `agents/runs-pipeline/` full logs of every run (the task text replaced by a note)

To run with Groq, set `GROQ_API_KEY` in your environment. Never put the key in a file inside
this folder.

## Limits and known bugs
- Very small numbers: one run per set-up, three per experimental condition.
- `board.py` lets an agent replace the whole draft with any text (run `exp-base-3`).
- `survey_tools.py` reads numbered commentary as questions; this broke two of the measures.
- The bugs are kept as they were, so the code matches the logs.

Experiments designed and run by Marharyta Shvets, December 2026. Code written together with
Claude (Anthropic).
