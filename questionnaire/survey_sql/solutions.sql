-- Solutions. Try exercises.md first, and open this only to check.
-- All numbers come from SIMULATED (invented) answers.

-- 1. How many respondents?
SELECT COUNT(*) FROM respondents;

-- 2. How did people answer Q1? (option ids 1-4 belong to Q1)
SELECT option_id, COUNT(*) FROM answers
WHERE question_id = 1
GROUP BY option_id;

-- 3. The same, with the answer text instead of the id (needs JOIN)
SELECT options.text, COUNT(*) AS n
FROM answers JOIN options ON options.id = answers.option_id
WHERE answers.question_id = 1
GROUP BY options.text
ORDER BY n DESC;

-- 4. Q8: how many who never considered tech said it did not seem possible with their education?
--    (silent exclusion)
SELECT COUNT(*) FROM answers
WHERE question_id = 8
AND option_id = (SELECT id FROM options WHERE question_id = 8 AND position = 2);

-- 5. Q3: of those who searched and found programmes, how many found NO direct entry?
--    (the closed loop: support only after enrolling in STEM)
SELECT options.text, COUNT(*) AS n
FROM answers JOIN options ON options.id = answers.option_id
WHERE answers.question_id = 3
GROUP BY options.text
ORDER BY n DESC;

-- 6. Q4: which requirement made people ineligible most often?
SELECT options.text, COUNT(*) AS n
FROM answers JOIN options ON options.id = answers.option_id
WHERE answers.question_id = 4
GROUP BY options.text
ORDER BY n DESC
LIMIT 3;

-- 7. The funnel: how many people reach each step?
SELECT COUNT(*) AS considered FROM answers            -- want now / thinking / decided against
WHERE question_id = 1 AND option_id IN (SELECT id FROM options WHERE question_id = 1 AND position IN (1, 2, 3));
SELECT COUNT(*) AS searched FROM answers
WHERE question_id = 2 AND option_id = (SELECT id FROM options WHERE question_id = 2 AND position = 1);
SELECT COUNT(*) AS applied FROM answers
WHERE question_id = 5 AND option_id = (SELECT id FROM options WHERE question_id = 5 AND position = 1);
SELECT options.text AS stage, COUNT(*) AS n
FROM answers JOIN options ON options.id = answers.option_id
WHERE answers.question_id = 6
GROUP BY options.text;

-- 8. Q7: outside barrier (ads required STEM) vs inside barrier (felt not a fit)
SELECT options.text, COUNT(*) AS n
FROM answers JOIN options ON options.id = answers.option_id
WHERE answers.question_id = 7
GROUP BY options.text
ORDER BY n DESC;

-- 9. Did people who found no direct entry (Q3 = position 2) apply less (Q5)?
SELECT options.text AS applied, COUNT(*) AS n
FROM answers JOIN options ON options.id = answers.option_id
WHERE answers.question_id = 5
AND answers.respondent_id IN (
    SELECT respondent_id FROM answers
    WHERE question_id = 3
    AND option_id = (SELECT id FROM options WHERE question_id = 3 AND position = 2))
GROUP BY options.text;

-- 10. Routing: which question comes after answer option 4 of Q1?
SELECT next_question_id FROM routes WHERE option_id = 4;

-- 11. Data check: did anyone answer Q2 although they chose "No, I didn't consider it" in Q1?
--     (should be 0 if the routing worked)
SELECT COUNT(*) FROM answers
WHERE question_id = 2
AND respondent_id IN (
    SELECT respondent_id FROM answers
    WHERE question_id = 1
    AND option_id = (SELECT id FROM options WHERE question_id = 1 AND position = 4));
