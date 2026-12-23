# Practice: finding the weak points of the transition funnel with SQL

**The data in `survey_SIMULATED.db` is invented.** 500 respondents were simulated with
made-up probabilities to practise queries on the questionnaire's structure. The
numbers say nothing about real women or real programmes. (The same note is in the
table `about`.)

## How to open it
- In the CS50 codespace: upload the file, then `sqlite3 survey_SIMULATED.db`.
  `.schema` shows the tables, `.mode table` makes output readable.
- On Windows: DB Browser for SQLite (free), tab "Execute SQL".

## Tables
- `questions (id, text, multi_choice)` - the 8 questions; multi_choice = 1 for "choose all"
- `options (id, question_id, position, text)` - answer options; `position` is 1, 2, 3...
  inside its question; `id` is unique across the whole survey
- `routes (question_id, option_id, next_question_id)` - where each answer leads;
  option_id NULL = any answer, next_question_id NULL = end
- `respondents (id)`
- `answers (respondent_id, question_id, option_id)` - one row per chosen option, so a
  "choose all" question can have several rows for one person

## Exercises

**With what you know from week 0 (SELECT, WHERE, COUNT):**
1. How many respondents are there? SELECT COUNT(*) FROM "respondents";
2. How many people chose each answer in Q1? (Look up the option ids of Q1 in `options`
   first, then count `answers` for each id.) 
SELECT SUM("option_id" = 1) AS "want_now",
          SUM("option_id" = 2) AS "thinkings",
           SUM("option_id" = 3) AS "declined",
          SUM("option_id" = 4) AS "didn't"
FROM "answers"
WHERE "question_id" = 1;

3. In Q8, how many people said they did not think a transition was possible with their
   education? This is the "silent exclusion" number. SELECT COUNT(*) AS "silent excl" FROM "answers" WHERE "option_id" = 29; 
4. Which question comes after option 4 of Q1? Use `routes`.

SELECT r.next_question_id, q.text
FROM routes r
LEFT JOIN questions q ON q.id = r.next_question_id
WHERE r.question_id = 1   -- или 'Q1'
  AND r.option_id = 4;

**Needs week 1 (GROUP BY, JOIN, subqueries with IN):**
5. Q1 again, but in one query, with the answer text instead of the id, most common first.
6. Q3: among those who searched, how many found no programme with direct entry?
   This is the closed loop: support only after enrolling in STEM.
7. Q4: the three requirements that made people ineligible most often.
8. The funnel: how many people considered a transition (Q1 options 1-3), searched (Q2),
   applied (Q5), and reached each stage in Q6? Where is the biggest drop?
9. Q7: compare the outside barrier ("The job ads required a STEM degree") with the
   inside one ("I felt my education was not a good fit").
10. Among those who found no direct entry in Q3, how many applied in Q5? Compare with
    everyone who searched.
11. Data check: did anyone answer Q2 after choosing "No, I didn't consider it" in Q1?
    If the routing worked, the answer must be 0.

## For the policy report
Each exercise from 3 on answers a policy question: where is the biggest loss, and what
lever would touch it (direct-entry programmes, changed eligibility rules, job ads without
a STEM-degree requirement, information campaigns). With real data, these queries would
be the report.

Solutions: `solutions.sql`. Try first.
