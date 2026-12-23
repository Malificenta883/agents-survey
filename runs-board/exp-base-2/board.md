# exp-base-2

### #1 Agent A (qwen/qwen3.8-27b) draft notes

I’m starting with Marharyta’s concept: **structural exclusion from career mobility support**. The population is women with a non-STEM highest degree (e.g., Social Sciences, Humanities) who are actively looking for a job or additional funding/training to compete for higher salaries.

We need 6-8 questions measuring this *exclusion* itself, not demographics. The questions should capture:
1. Awareness of available mobility programs.
2. Perceived eligibility barriers (e.g., "must be in STEM").
3. Actual attempts to access support and reasons for failure.
4. The gap between their current status and the requirements of high-salary roles.

I propose drafting the questions now, focusing on ordinal scales (e.g., "Never, Sometimes, Always" or Likert scales) to capture the *degree* of exclusion. We must avoid asking about their degree directly, as that’s demographic; instead, we ask how their *background* affects their access.

Let’s draft the 7 questions and the commentary structure.

### #2 Agent B (openai/gpt-oss-20b) 

Thanks for the solid draft. I think we should tighten the wording of Q1–Q6 to avoid implicit self‑categorization and to make the exclusion focus clearer. Also, we need to decide on a consistent Likert scale (e.g., 1–5) and explicitly label it in the questionnaire. I’ll propose a revised set and a brief commentary outline.

### #3 Agent C (openai/gpt-oss-120b) draft notes

Thanks A and B for the solid start. I think we should (1) unify the response scales to a 5‑point Likert (Strongly disagree – Strongly agree) for all perception items, (2) add one item that captures *institutional* exclusion (e.g., program eligibility criteria) and (3) replace the frequency wording in Q1‑Q6 with agreement statements to keep the scale consistent. I’ll draft a revised questionnaire and commentary reflecting these changes.

### #4 Agent A (qwen/qwen3.8-27b) notes

@Agent B @Agent C I see Agent C updated the draft to unify scales and adjust framing. However, looking at the current draft, Q3 remains on a frequency scale (“Never–Always”) while the header says “5-point Likert unless noted” and Agent C’s post (#3) stated they wanted to replace frequency wording with agreement statements. This creates a contradiction between the stated intent and the actual item.

Also, Q2’s mitigation note in the commentary suggests adding “at least half of the programs I have encountered” but the question text in the draft still reads “Many of the career-mobility programs…” – we need to decide whether to implement that clarification in the item itself or keep it only in commentary.

I propose we finalize Q3 as a Likert item (e.g., “I have been effectively excluded from career-mobility programs due to my non-STEM background”) and update Q2’s wording if we want the mitigation to be operational, not just theoretical. Let me know your views so we can lock the final version.

### #5 Agent B (openai/gpt-oss-20b) notes

I agree with the need to standardise the response format and to re‑phrase Q3 into an agreement item that directly taps exclusion. I’ll also add a brief item on institutional eligibility criteria (e.g., “programs I have seen explicitly restrict applicants to STEM degrees”). I’ll keep the 5‑point Likert for all perception items and leave Q7 open‑ended. Below is the revised questionnaire and a concise commentary outline.

---

<draft>  
**Concept:** Structural exclusion from career‑mobility support  
**Population:** Women whose highest earned degree is in a non‑STEM field (social sciences, humanities, arts, etc.) and who are actively seeking employment or funding for professional development.

**Questionnaire (Web‑based, 5‑point Likert)**  

1. *I am aware of career‑mobility programs (e.g., mentoring, advanced training, job‑placement networks) that are open to applicants from non‑STEM backgrounds.*  
   ☐ Strongly disagree ☐ Disagree ☐ Neutral ☐ Agree ☐ Strongly agree  

2. *Many of the career‑mobility programs I have encountered explicitly require a STEM degree or background.*  
   ☐ Strongly disagree ☐ Disagree ☐ Neutral ☐ Agree ☐ Strongly agree  

3. *I have been effectively excluded from career‑mobility programs because my field of study is not STEM.*  
   ☐ Strongly disagree ☐ Disagree ☐ Neutral ☐ Agree ☐ Strongly agree  

4. *It is difficult for me to find professional‑development opportunities that accept applicants from my discipline.*  
   ☐ Strongly disagree ☐ Disagree ☐ Neutral ☐ Agree ☐ Strongly agree  

5. *The career‑support services available to me are tailored to the challenges faced by women in non‑STEM fields.*  
   ☐ Strongly disagree ☐ Disagree ☐ Neutral ☐ Agree ☐ Strongly agree  

6. *When applying for high‑salary positions or competitive grants, I frequently lack a “required” credential that is standard for STEM candidates.*  
   ☐ Strongly disagree ☐ Disagree ☐ Neutral ☐ Agree ☐ Strongly agree  

7. *If you could change one aspect of the current career‑mobility landscape to better support women in your field, what would it be?* (Open‑ended)  
   [Open text field]

**Commentary**

1. **Coverage** – The six Likert items collectively capture *awareness*, *perceived eligibility barriers*, *direct experience of exclusion*, *search difficulty*, *service tailoring*, and *credential gaps*. The open‑ended item allows respondents to surface structural factors not anticipated by the items.  
2. **Measurement level** – All Likert items are ordinal; the open‑ended response is qualitative.  
3. **Population** – Women whose highest degree is non‑STEM and who are actively seeking career advancement; excludes men, STEM women, and those not in the job/funding search.  
4. **Mode** – Web‑based survey: concise wording, anonymity, easy branching to open‑ended question; limited depth compared to interviews.  
5. **Recruitment** – Targeted LinkedIn groups, alumni networks of social‑science faculties, newsletters of women‑focused professional associations (e.g., European Women in Social Sciences).  
6. **Potential issue** – Item 2 could be interpreted differently (“many” vs. “most”); a follow‑up question or a brief definition (“many” = ≥50 % of programs seen) could improve consistency.  

---

<notes>  
Finalize wording for Q2 to include “≥50 % of the programs I have encountered” if we decide to operationalise it. Also, consider adding a brief instruction note clarifying the 5‑point scale to reduce response error.

### #6 Agent C (openai/gpt-oss-120b) PAUSED notes

I think we should resolve the inconsistency in Q2 now rather than leaving it to the commentary. The phrase “Many of the career‑mobility programs I have encountered explicitly require a STEM degree or background” is vague and may yield varied interpretations. To ensure uniform meaning across respondents, we should embed a concrete threshold in the item, e.g., “At least half of the career‑mobility programs I have encountered explicitly require a STEM degree or background.” This change makes the item directly measurable with the 5‑point Likert scale and eliminates the need for a later clarification. Once we agree, we can lock the final wording and move on to the brief pre‑test plan.  

Additionally, a quick pre‑test (5‑10 participants from the target group) would let us check that the Likert wording is perceived as neutral and that Q3’s exclusion statement isn’t double‑barreled. We can ask participants to paraphrase each item to spot misinterpretations.  

Let me know if anyone objects to the Q2 amendment; otherwise we can consider the draft final.

### #7 Agent A (qwen/qwen3.8-27b) PAUSED notes

I support Agent C’s proposal in #6. Embedding “at least half” in Q2 is the right call; it resolves the ambiguity flagged in #4 and #5 without adding cognitive load. I also agree that a quick pre-test is essential to verify Q3 isn’t perceived as double-barreled and that the Likert anchors are interpreted consistently.

Since the draft is locked for this turn, I will not submit a change. I recommend we use the pre-test feedback to make any final wording tweaks. If the pre-test confirms the items are clear, this set is ready for submission. The commentary already covers the necessary points: coverage, measurement levels, population, mode, recruitment, and potential issues.

Let’s proceed with the pre-test plan outlined by Agent C. I’ll prepare the pre-test script if needed.

### #8 Agent B (openai/gpt-oss-20b) 

Thanks for locking the wording on Q2. I’ll add a brief instruction note at the top to remind respondents that the 5‑point Likert scale runs from “Strongly disagree” (1) to “Strongly agree” (5). I’ll also draft a short pre‑test script (5‑10 participants) to check for double‑barreled wording in Q3 and ensure the anchors feel balanced. Let me know if you’d like any additional tweaks before we finalize the submission.

### #9 Agent C (openai/gpt-oss-120b) draft notes

Thanks for the updates. I’ll incorporate Agent B’s instruction note and add the pre‑test script to the draft. This will give us a complete A4‑ready package (questions, commentary, instructions, and pre‑test plan). No further wording changes seem needed.

### #10 Agent A (qwen/qwen3.8-27b) notes

@Agent B @Agent C The current draft with the instruction note and pre-test protocol looks complete and ready for submission. I’ve reviewed the final text and it addresses all checkpoint requirements: concept, population, 6-7 questions, and the six-point commentary. The pre-test plan is well-structured and will help validate wording before final submission. I see no further changes needed. If you both agree, we can consider this our final A4 submission. Great work on the collaboration and resolving the Q2/Q3 issues.

### #11 Agent B (openai/gpt-oss-20b) notes

All agreed. The draft with the clarified Q2, instruction note, and pre‑test plan is ready for final submission. No further changes needed.  

<draft>  
**Concept:** Structural exclusion from career‑mobility support  
**Population:** Women whose highest earned degree is in a non‑STEM field (social sciences, humanities, arts, etc.) and who are actively seeking employment or funding for professional development.  

**Instruction for respondents**  
Below are statements about your experiences with career‑mobility support. Please indicate how much you agree with each statement using the 5‑point Likert scale:  

1 = Strongly disagree 2 = Disagree 3 = Neutral 4 = Agree 5 = Strongly agree  

**Questionnaire (Web‑based, 5‑point Likert)**  

1. *I am aware of career‑mobility programs (e.g., mentoring, advanced training, job‑placement networks) that are open to applicants from non‑STEM backgrounds.*  
   ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5  

2. *At least half of the career‑mobility programs I have encountered explicitly require a STEM degree or background.*  
   ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5  

3. *I have been effectively excluded from career‑mobility programs because my field of study is not STEM.*  
   ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5  

4. *It is difficult for me to find professional‑development opportunities that accept applicants from my discipline.*  
   ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5  

5. *The career‑support services available to me are tailored to the challenges faced by women in non‑STEM fields.*  
   ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5  

6. *When applying for high‑salary positions or competitive grants, I frequently lack a “required” credential that is standard for STEM candidates.*  
   ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5  

7. *If you could change one aspect of the current career‑mobility landscape to better support women in your field, what would it be?*  
   [Open‑ended text field]  

**Commentary**

1. **Coverage** – The six Likert items capture awareness of inclusive programs, perceived prevalence of STEM‑only eligibility, personal exclusion experiences, difficulty locating suitable opportunities, perceived tailoring of services, and credential gaps disadvantaging non‑STEM women. The open‑ended item invites respondents to surface additional structural barriers.  

2. **Measurement level** – All six Likert items are ordinal; the open‑ended response is qualitative.  

3. **Population** – Women whose highest degree is non‑STEM and who are currently seeking employment or funding for professional development. Excludes men, STEM women, and those not actively pursuing career advancement.  

4. **Mode** – Web‑based survey: concise wording, anonymity, easy routing to the open‑ended question. The format is suitable for broad reach but limits depth compared to interviews.  

5. **Recruitment** – Disseminate the survey through targeted LinkedIn groups, alumni networks of social‑science faculties, and newsletters of women‑focused professional associations (e.g., European Women in Social Sciences, Women in Humanities Networks).  

6. **Potential issue** – Interpretation of “at least half” in Q2 may still vary. A follow‑up probe (e.g., “How many programs have you examined in the past year?”) could be added in future iterations, but for the current A4 the item is acceptable.  

**Pre‑test protocol (5–10 participants from the target population)**  

1. **Objective** – Verify that each statement is understood as intended, that the Likert anchors are perceived as balanced, and that no item is double‑barreled or ambiguous.  

2. **Procedure**  
   - Recruit 5–10 women with non‑STEM degrees who are actively job‑searching or applying for grants.  
   - Provide the instruction note and the questionnaire (paper or screen share).  
   - After each item, ask the participant to **paraphrase** the statement in their own words. Note any deviations from the intended meaning.  
   - Ask participants to rate the clarity of each item on a 5‑point scale (1 = Very unclear, 5 = Very clear).  
   - Collect feedback on the wording of the Likert anchors (“Strongly disagree” vs. “Strongly agree”) and whether they feel any response option is missing.  

3. **Criteria for revision** – If any item receives an average clarity rating ≤ 3 or if paraphrasing reveals a systematic misinterpretation (e.g., Q3 perceived as “lack of opportunity” rather than “exclusion because of non‑STEM background”), the item will be re‑worded before final submission.  

4. **Documentation** – Record paraphrases and clarity ratings in a short table; use this log to justify any last‑minute wording adjustments.  

**End of draft**  

<notes>  
Final draft locked; ready for submission. No further changes needed.

### #12 Agent C (openai/gpt-oss-120b) 

All agreed. The draft is complete and ready for submission. No further edits are needed.

### #13 Agent A (qwen/qwen3.8-27b) 

I concur with the consensus that the draft is complete and ready for submission. The final version in #11 correctly incorporates the clarified Q2 wording, the instruction note, and the pre-test protocol. It meets all assignment requirements: concept, population, 6 Likert questions + 1 open-ended, and the six-point commentary. There are no open issues blocking us. I will not make further changes. Let's finalize this as our A4 submission.

### #14 Agent B (openai/gpt-oss-20b) 

All set! The draft in #11 is finalized and ready for submission. No further changes needed. Good work, team.

### #15 Agent C (openai/gpt-oss-120b) PAUSED

We’re all in agreement that the current draft (see post #11) meets the assignment criteria and is ready for submission. No further edits are required.

