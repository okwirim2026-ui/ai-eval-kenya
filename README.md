# How well do AI tools answer Kenyan school questions in English and Kiswahili?

A small, open **Level 1 (model) evaluation** of general-purpose AI chat tools on Kenyan Junior School Grade 7 Mathematics and Integrated Science questions, asked in **English and Kiswahili**.

Author: Moses Okwiri, Mombasa, Kenya
Method: follows Level 1 of the [Generative AI Evaluation Playbook](https://eval.playbook.org.ai/) (IDinsight, Center for Global Development, The Agency Fund): *Does the AI system perform as intended?*

## Evaluation questions

1. **Accuracy:** How often does each AI tool give a correct answer?
2. **Language gap:** Is performance lower in Kiswahili than in English on the *same* question?
3. **Explanation quality:** Are explanations clear and suitable for a Grade 7–9 learner?
4. **Consistency:** Does the tool give the same quality of answer when asked twice?
5. **Speed:** How long does a response take?
6. **Errors:** What kinds of mistakes are most common?

## Design

- **Paired questions.** Every question exists in English and Kiswahili with the same `pair_id`, so differences between languages are not caused by different questions.
- **Golden dataset.** Each question has a reference answer agreed in advance (`data/questions.csv`).
- **Two runs.** Each question is asked twice, in a fresh chat each time, to measure consistency.
- **Human scoring with a rubric** (`rubric.md`). Scores are 0–2 on four criteria, plus a safety flag.
- **Tools compared:** three free AI chat tools: ChatGPT (free version), Google Gemini (free version) and Meta AI in WhatsApp. Pawa AI, a Swahili-focused model, will be added once API access is confirmed (pending). Record the exact tool, version and date in `data/responses.csv`.

## Folder structure

```
data/
  questions.csv          the golden dataset (EN + SW pairs)
  responses_template.csv where you record each AI answer
  scores_template.csv    where you record rubric scores
  demo/                  made-up demo data to test the script (NOT real results)
rubric.md                scoring guide
src/analyze.py           turns scores into a summary table and HTML dashboard
results/                 outputs (created by the script)
```

## How to run the evaluation

1. **Check the questions.** Review `data/questions.csv`. Ask a teacher to confirm the questions match the CBC Junior School curriculum and that the Kiswahili wording is natural. Extend to 25–50 pairs.
2. **Collect answers.** For each tool, each question and each run (1 and 2): open a *new chat*, paste the question, time the response, and copy the answer into `data/responses.csv` (copy from the template).
3. **Score answers.** Using `rubric.md`, score each response in `data/scores.csv` (copy from the template). Ideally a second person scores 20% of responses to check agreement.
4. **Analyse.**
   ```
   pip install -r requirements.txt
   python src/analyze.py
   ```
   This writes `results/summary.csv` and `results/report.html`.
5. **Publish.** Push the folder to GitHub and share a short write-up of the findings on LinkedIn.

To test the script before you have real data:
```
python src/analyze.py --demo
```

## Data provenance

All 25 question pairs are original items written for this project, each based on a specific learning outcome in the KICD Junior School Grade 7 Mathematics and Integrated Science curriculum designs (2024 revision). No KICD/KNEC exam items, learners, schools or personal data are used. Questions were checked by a Kiswahili-speaking teacher before data collection [add name/date after review].

## Related work

- Boos, M., Lelièvre, M., You, S., Dodge, E., Murray, T., Mwangi, E. N., Vasselli, J. and Garrod, O. (2026). *From Linguistic Knowledge to Decodable Text: A Benchmark Ladder for Kiswahili Literacy.* NeurIPS 2026, GlobalSouthAI affinity event (IDinsight and Fab AI). A Kiswahili benchmark aligned with Kenya's Tusome early-reading curriculum, scored with automated word-level checks; it reports a large gap between frontier models and smaller, deployable ones. [Abstract](https://neurips.cc/virtual/2026/loc/sydney/162754) · [Project page](https://decodability-checker.idinsight.io/)

This project complements that work: it covers Grade 7 maths and science rather than early reading, and uses human rubric scoring of accuracy and explanation quality rather than automated checks.

## Limitations

- Small sample; results show patterns, not definitive rankings.
- Human scoring involves judgement; the rubric and a second scorer reduce this.
- Free AI tools change often; results apply to the date and version recorded.

## Licence

Code: MIT. Questions and results: CC BY 4.0.
