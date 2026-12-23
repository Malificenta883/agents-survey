# p-2

Drafter qwen/qwen3.8-27b, cutter openai/gpt-oss-20b, auditor openai/gpt-oss-120b, 7 requests.

## The questionnaire

**Q1. To what extent do you agree with the statement: 'Major employers and grant committees systematically disadvantage candidates with non-STEM education backgrounds, regardless of their actual skills or experience.'**  
- Strongly disagree
- Disagree
- Neutral
- Agree
- Strongly agree

**Q2. In the past 12 months, have you been invited to participate in any career mobility programs, mentorship schemes, or networking events specifically designed for women in your field?**  
- Yes, multiple times
- Yes, once
- No, but I have seen them advertised
- No, and I have not seen them advertised

**Q3a. How often do you need to explain your degree to employers?**  
- Never
- Rarely
- Sometimes
- Often
- Always

**Q3b. How often do you need to explain your degree to funding bodies?**  
- Never
- Rarely
- Sometimes
- Often
- Always

**Q4. Have you applied for any additional financial support, grants, or scholarships intended to help you acquire new skills or bridge career gaps in the last 2 years?**  
- Yes, and I was successful
- Yes, but I was unsuccessful
- No, because I did not think I qualified
- No, because I was unaware of such opportunities
- No, for other reasons

**Q5. Compared to male colleagues or peers with similar years of experience but STEM degrees, how do you perceive the salary offers you have received or expect to receive?**  
- Significantly lower
- Slightly lower
- About the same
- Slightly higher
- Significantly higher

**Q6. How confident are you that your professional network would actively support you if you were to seek a high-level role or significant grant in a field traditionally dominated by STEM professionals?**  
- Not confident at all
- Slightly confident
- Moderately confident
- Very confident
- Extremely confident

**Q7. How fair do you feel the current job market or grant application process is for candidates whose primary education is in Social Sciences or Humanities, rather than STEM?**  
- Very unfair
- Somewhat unfair
- Neutral / Fair
- Somewhat fair
- Very fair

## Still failing at the last audit

- Q1: BARREL (employers and grant committees); FRAMING (systematically disadvantage)
- Q3a: FRAMING (need to explain)
- Q3b: FRAMING (need to explain)
- Q7: BARREL (job market or grant application process)

## History of each question

### Q1 (Perceived Structural Barriers)
- {"round": 0, "event": "drafted", "text": "To what extent do you agree with the statement: 'Major employers and grant committees systematically disadvantage candidates with non-STEM education backgrounds, regardless of their actual skills or experience.'", "options": ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]}
- {"round": 1, "event": "audit", "verdict": "FAIL", "fails": [{"code": "FRAMING", "word": "systematically disadvantage"}], "auditor_said": "FAIL", "dropped_fails": []}
- {"round": 1, "event": "edit", "action": "shorten", "versions": [{"id": "Q1", "text": "Do you think employers and grant committees disadvantage candidates with non-STEM backgrounds?", "options": ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]}], "new_words": ["think"], "decision": "REJECT", "reason": "Removing 'systematically' and 'regardless of skills' weakens the measurement of structural exclusion, which is the core concept."}
- {"round": 2, "event": "audit", "verdict": "FAIL", "fails": [{"code": "BARREL", "word": "employers and grant committees"}, {"code": "FRAMING", "word": "systematically disadvantage"}], "auditor_said": "FAIL", "dropped_fails": []}

### Q2 (Exclusion from Support Networks)
- {"round": 0, "event": "drafted", "text": "In the past 12 months, have you been invited to participate in any career mobility programs, mentorship schemes, or networking events specifically designed for women in your field?", "options": ["Yes, multiple times", "Yes, once", "No, but I have seen them advertised", "No, and I have not seen them advertised"]}
- {"round": 1, "event": "audit", "verdict": "PASS", "fails": [], "auditor_said": "PASS", "dropped_fails": []}
- {"round": 2, "event": "audit", "verdict": "PASS", "fails": [], "auditor_said": "PASS", "dropped_fails": []}

### Q3a (Credential Devaluation)
- {"round": 0, "event": "drafted", "text": "How often do you have to justify or 'defend' the relevance of your specific degree or major to potential employers or funding bodies?", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"]}
- {"round": 1, "event": "audit", "verdict": "FAIL", "fails": [{"code": "FRAMING", "word": "have to justify"}], "auditor_said": "FAIL", "dropped_fails": []}
- {"round": 1, "event": "edit", "action": "split", "versions": [{"id": "Q3a", "text": "How often do you need to explain your degree to employers?", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"]}, {"id": "Q3b", "text": "How often do you need to explain your degree to funding bodies?", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"]}], "new_words": ["explain", "need"], "decision": "ACCEPT", "reason": "Splitting employers and funding bodies aligns with the population's dual focus on jobs and grants, improving specificity."}
- {"round": 1, "event": "split from Q3"}
- {"round": 2, "event": "audit", "verdict": "FAIL", "fails": [{"code": "FRAMING", "word": "need to explain"}], "auditor_said": "FAIL", "dropped_fails": []}

### Q3b (Credential Devaluation)
- {"round": 0, "event": "drafted", "text": "How often do you have to justify or 'defend' the relevance of your specific degree or major to potential employers or funding bodies?", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"]}
- {"round": 1, "event": "audit", "verdict": "FAIL", "fails": [{"code": "FRAMING", "word": "have to justify"}], "auditor_said": "FAIL", "dropped_fails": []}
- {"round": 1, "event": "edit", "action": "split", "versions": [{"id": "Q3a", "text": "How often do you need to explain your degree to employers?", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"]}, {"id": "Q3b", "text": "How often do you need to explain your degree to funding bodies?", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"]}], "new_words": ["explain", "need"], "decision": "ACCEPT", "reason": "Splitting employers and funding bodies aligns with the population's dual focus on jobs and grants, improving specificity."}
- {"round": 1, "event": "split from Q3"}
- {"round": 2, "event": "audit", "verdict": "FAIL", "fails": [{"code": "FRAMING", "word": "need to explain"}], "auditor_said": "FAIL", "dropped_fails": []}

### Q4 (Access to Additional Funding)
- {"round": 0, "event": "drafted", "text": "Have you applied for any additional financial support, grants, or scholarships intended to help you acquire new skills or bridge career gaps in the last 2 years?", "options": ["Yes, and I was successful", "Yes, but I was unsuccessful", "No, because I did not think I qualified", "No, because I was unaware of such opportunities", "No, for other reasons"]}
- {"round": 1, "event": "audit", "verdict": "FAIL", "fails": [{"code": "SCALE", "word": "Yes, and I was successful"}], "auditor_said": "FAIL", "dropped_fails": []}
- {"round": 1, "event": "edit blocked by script", "new_terms": ["succeeded"], "versions": [{"id": "Q4", "text": "In the past 2 years, have you applied for financial support to learn new skills or bridge career gaps?", "options": ["Yes, and I succeeded", "Yes, but I was unsuccessful", "No, because I didn't qualify", "No, because I didn't know", "No, for other reasons"]}]}
- {"round": 2, "event": "audit", "verdict": "PASS", "fails": [], "auditor_said": "PASS", "dropped_fails": []}

### Q5 (Salary Competitiveness Perception)
- {"round": 0, "event": "drafted", "text": "Compared to male colleagues or peers with similar years of experience but STEM degrees, how do you perceive the salary offers you have received or expect to receive?", "options": ["Significantly lower", "Slightly lower", "About the same", "Slightly higher", "Significantly higher"]}
- {"round": 1, "event": "audit", "verdict": "FAIL", "fails": [{"code": "BARREL", "word": "male colleagues"}, {"code": "FRAMING", "word": "compared to male colleagues"}, {"code": "LENGTH", "word": "Compared to male colleagues or peers with similar years of experience but STEM degrees"}], "auditor_said": "FAIL", "dropped_fails": []}
- {"round": 1, "event": "edit", "action": "shorten", "versions": [{"id": "Q5", "text": "How do you perceive your salary offers compared to peers with similar experience?", "options": ["Significantly lower", "Slightly lower", "About the same", "Slightly higher", "Significantly higher"]}], "new_words": [], "decision": "REJECT", "reason": "Removing 'STEM degrees' from the comparison group makes the benchmark ambiguous and fails to isolate the structural penalty for non-STEM backgrounds."}
- {"round": 2, "event": "audit", "verdict": "PASS", "fails": [], "auditor_said": "PASS", "dropped_fails": []}

### Q6 (Professional Isolation)
- {"round": 0, "event": "drafted", "text": "How confident are you that your professional network would actively support you if you were to seek a high-level role or significant grant in a field traditionally dominated by STEM professionals?", "options": ["Not confident at all", "Slightly confident", "Moderately confident", "Very confident", "Extremely confident"]}
- {"round": 1, "event": "audit", "verdict": "PASS", "fails": [], "auditor_said": "PASS", "dropped_fails": []}
- {"round": 2, "event": "audit", "verdict": "PASS", "fails": [], "auditor_said": "PASS", "dropped_fails": []}

### Q7 (Perceived Competitiveness)
- {"round": 0, "event": "drafted", "text": "How fair do you feel the current job market or grant application process is for candidates whose primary education is in Social Sciences or Humanities, rather than STEM?", "options": ["Very unfair", "Somewhat unfair", "Neutral / Fair", "Somewhat fair", "Very fair"]}
- {"round": 1, "event": "audit", "verdict": "PASS", "fails": [], "auditor_said": "PASS", "dropped_fails": []}
- {"round": 2, "event": "audit", "verdict": "FAIL", "fails": [{"code": "BARREL", "word": "job market or grant application process"}], "auditor_said": "FAIL", "dropped_fails": []}
- {"round": 2, "event": "edit", "action": "shorten", "versions": [{"id": "Q7", "text": "How fair do you feel the hiring process is for candidates whose primary education is in Social Sciences or Humanities, rather than STEM?", "options": ["Very unfair", "Somewhat unfair", "Neutral", "Fair", "Somewhat fair", "Very fair"]}], "new_words": ["hiring"], "decision": "REJECT", "reason": "The original wording covers both job markets and grant applications, which is essential to the defined population seeking either, whereas 'hiring' excludes the grant-seeking segment."}
