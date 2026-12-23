"""Build survey_SIMULATED.db: the questionnaire, its routing, and 500 INVENTED respondents.

The answers are simulated with made-up probabilities. They are for practising SQL
on the questionnaire's structure only: they say nothing about real women or real
programmes. The table `about` repeats this inside the database.

  python make_db.py            # writes survey_SIMULATED.db next to this file
"""
import pathlib
import random
import sqlite3

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE / "survey_SIMULATED.db"

QUESTIONS = [  # id, text, multi_choice, options
    (1, "In the past 3 years, have you considered a transition from your field to the tech area?", 0,
     ["Yes, I want it now", "I am thinking about it, but haven't decided yet",
      "I considered it, but decided against it", "No, I didn't consider it"]),
    (2, "In the past 12 months, have you searched for programmes (scholarships, courses, internships) "
        "that could help you move into tech?", 0, ["Yes", "No"]),
    (3, "Among the programmes you found, was there at least one you could apply to without first being "
        "enrolled in a STEM BSc/MSc?", 0,
     ["Yes", "No, all of them required STEM enrolment", "The programmes did not say",
      "I did not find any programmes"]),
    (4, "Did any of these programmes have requirements that made you ineligible? Choose all that apply.", 1,
     ["A previous STEM degree", "An age limit", "I had to be a current student",
      "I had to have graduated recently", "Citizenship", "Experience in tech", "None of these", "Other"]),
    (5, "In the past 12 months, have you applied for any junior position or internship in tech?", 0,
     ["Yes", "No"]),
    (6, "What is the furthest stage you reached?", 0,
     ["Rejected before any interview", "Invited to an interview, but no offer", "Received an offer"]),
    (7, "What stopped you from applying? Choose all that apply.", 1,
     ["The job ads required a STEM degree", "I felt my education was not a good fit",
      "I did not plan to apply yet", "Other"]),
    (8, "Why didn't you consider a transition to the tech area? Choose all that apply.", 1,
     ["I am not interested in the tech area", "I did not think it was possible with my education", "Other"]),
]

# routing: (question, option position or None for "any answer"), next question (None = end)
ROUTES = [(1, 1, 2), (1, 2, 2), (1, 3, 2), (1, 4, 8),
          (2, 1, 3), (2, 2, 5),
          (3, 1, 4), (3, 2, 4), (3, 3, 4), (3, 4, 5),
          (4, None, 5),
          (5, 1, 6), (5, 2, 7),
          (6, None, None), (7, None, None), (8, None, None)]


def simulate(rng):
    """One invented respondent following the routing. Returns {question: [option positions]}."""
    a = {}
    q1 = rng.choices([1, 2, 3, 4], [25, 25, 15, 35])[0]
    a[1] = [q1]
    if q1 == 4:
        pick = [p for p, pr in [(1, .6), (2, .35), (3, .08)] if rng.random() < pr] or [1]
        a[8] = pick
        return a
    searched = rng.random() < {1: .7, 2: .4, 3: .5}[q1]
    a[2] = [1 if searched else 2]
    direct = None
    if searched:
        direct = rng.choices([1, 2, 3, 4], [20, 45, 15, 20])[0]
        a[3] = [direct]
        if direct != 4:
            probs = [(1, .5), (2, .15), (3, .25), (4, .2), (5, .1), (6, .3), (8, .05)]
            pick = [p for p, pr in probs if rng.random() < pr]
            a[4] = pick or [7]
    p_apply = {1: .45, 2: .15, 3: .1}[q1] + (.15 if direct == 1 else 0)
    applied = rng.random() < p_apply
    a[5] = [1 if applied else 2]
    if applied:
        a[6] = [rng.choices([1, 2, 3], [60, 30, 10])[0]]
    else:
        probs = [(1, .45), (2, .4), (3, .55 if q1 == 2 else .2), (4, .05)]
        a[7] = [p for p, pr in probs if rng.random() < pr] or [2]
    return a


def main():
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript("""
    CREATE TABLE about (note TEXT);
    CREATE TABLE questions (id INTEGER PRIMARY KEY, text TEXT, multi_choice INTEGER);
    CREATE TABLE options (id INTEGER PRIMARY KEY, question_id INTEGER REFERENCES questions(id),
                          position INTEGER, text TEXT);
    CREATE TABLE routes (question_id INTEGER REFERENCES questions(id),
                         option_id INTEGER REFERENCES options(id),          -- NULL: any answer
                         next_question_id INTEGER REFERENCES questions(id)); -- NULL: end
    CREATE TABLE respondents (id INTEGER PRIMARY KEY);
    CREATE TABLE answers (respondent_id INTEGER REFERENCES respondents(id),
                          question_id INTEGER REFERENCES questions(id),
                          option_id INTEGER REFERENCES options(id));
    """)
    con.execute("INSERT INTO about VALUES (?)", (
        "SIMULATED DATA. The 500 respondents and all their answers are invented with made-up "
        "probabilities, only to practise SQL on the questionnaire's structure. They are not findings.",))
    opt_id = {}
    next_id = 1
    for qid, text, multi, opts in QUESTIONS:
        con.execute("INSERT INTO questions VALUES (?, ?, ?)", (qid, text, multi))
        for pos, o in enumerate(opts, start=1):
            con.execute("INSERT INTO options VALUES (?, ?, ?, ?)", (next_id, qid, pos, o))
            opt_id[(qid, pos)] = next_id
            next_id += 1
    for q, pos, nxt in ROUTES:
        con.execute("INSERT INTO routes VALUES (?, ?, ?)", (q, opt_id[(q, pos)] if pos else None, nxt))
    rng = random.Random(2026)
    for rid in range(1, 501):
        con.execute("INSERT INTO respondents VALUES (?)", (rid,))
        for q, positions in simulate(rng).items():
            for pos in positions:
                con.execute("INSERT INTO answers VALUES (?, ?, ?)", (rid, q, opt_id[(q, pos)]))
    con.commit()
    con.close()
    print(f"wrote {DB} (SIMULATED: 500 invented respondents)")


if __name__ == "__main__":
    main()
