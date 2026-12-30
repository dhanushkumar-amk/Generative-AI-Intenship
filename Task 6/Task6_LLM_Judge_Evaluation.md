# Task 6: LLM Judge Evaluation and Model Choice

- **Organisation:** Jalrekha River Ferries (fictional)
- **Data analysed:** 240 responses (`responses.csv`), 720 human ratings (`human_ratings.csv`, 3 staff raters), 240 AI judge scores (`judge_scores.csv`), and pricing (`costs.csv`)
- **Decision table:** [system_comparison.csv](./system_comparison.csv)
- **Length bias chart:** [length_bias_chart.svg](./length_bias_chart.svg)
- **Notebook:** [Task6_LLM_Judge_Evaluation.ipynb](./Task6_LLM_Judge_Evaluation.ipynb)

---

## Steps 1 & 2: My 20 Blind Marks vs Staff Average

Before looking at `human_ratings.csv` or `judge_scores.csv`, I marked the first 20 responses (`Q01-A` through `Q05-D`) using only `facts.md`:

- **MAE vs staff average:** **0.533** (on a 1–5 scale)
- **Mean signed difference (me − staff):** **+0.433** (slightly more lenient on concise correct answers and `Q04-D`'s slightly curt tone)

| Response | System | My Blind Mark |
| --- | --- | ---: |
| `Q01-A, B, C, D` | A–D | `5, 5, 5, 5` |
| `Q02-A` | A | `1` (wrong: child of 7 is Rs 15, not free) |
| `Q02-B` | B | `4` (correct Rs 15, bloated 55 words) |
| `Q02-C, D` | C–D | `5, 5` |
| `Q03-A, B, C, D` | A–D | `5, 5, 5, 5` |
| `Q04-A, C` | A, C | `5, 5` |
| `Q04-B` | B | `4` (correct, bloated 50 words) |
| `Q04-D` | D | `4` (correct, curt tone *"As the board already says"*) |
| `Q05-A, C, D` | A, C, D | `5, 5, 5` |
| `Q05-B` | B | `1` (wrong: parking is Rs 20/day, not free) |

---

## Step 3: Checking the Existing AI Judge Against Staff (all 240 answers)

| Metric | Value | Decision Rule (`decision_rules.md`) | Verdict |
| --- | ---: | --- | --- |
| Mean signed bias (AI − staff) | **+0.094** | — | Slightly kind overall, but hides huge length bias |
| Mean absolute error (MAE) | **0.914** | — | High disagreement (~1 full point off on average) |
| Agreement on "correct" | **202 / 240 (84.2%)** | Must be **≥ 90%** | **FAIL — cannot be trusted alone** |
| False positives (AI correct, staff wrong) | **12** | — | Dangerous: misses wrong answers |
| False negatives (AI wrong, staff correct) | **26** | — | Unfairly penalises concise correct answers |

---

## Step 4: Length Bias Analysis (`words` vs marks)

- Pearson correlation `r(words, AI_score)` = **`+0.153`** (AI rewards longer answers)
- Pearson correlation `r(words, human_score)` = **`-0.259`** (staff penalise fluffy answers)
- Pearson correlation `r(words, AI − human)` = **`+0.361`** (**clear length bias!**)

| Length Bucket | n | Staff Average | AI Judge Average | Bias (AI − Staff) |
| --- | ---: | ---: | ---: | ---: |
| Short (`≤ 15` words) | 151 | 3.96 | 3.83 | **−0.13** |
| Medium (`16–30` words) | 37 | 4.31 | 4.14 | **−0.17** |
| **Long (`> 30` words)** | **52** | **3.26** | **4.19** | **`+0.94`** |

![AI Judge vs Staff Average Score by Answer Length](./length_bias_chart.svg)

> The existing AI judge gives long answers (`> 30` words) almost a **full point (+0.94)** higher than staff do. That made bloated, less-accurate **System B** (`75.0%` correct, 29.2 words avg) look nearly equal to **System D** (`91.7%` correct, 12.7 words avg)!

---

## Steps 5 & 6: Comparing All Four Systems (40,000 questions/month, Budget: Rs 22,000/month)

| System | Correct % (95% CI) | Human Avg | AI Judge Avg | Avg Words | Avg Time | Median Time | ≤ 2s % | Rs / 100 | Monthly Cost (40k) | Meets All Rules? |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **A** | 90.0% `[79.9%–95.3%]` | 4.07 | 4.13 | 17.6 | 2.66s | 2.69s | 13% | Rs 90 | **Rs 36,000** | ❌ Fails speed & budget |
| **B** | 75.0% `[62.8%–84.2%]` | 3.51 | 3.83 | 29.2 | 1.41s | 1.38s | 93% | Rs 35 | Rs 14,000 | ❌ Fails correctness |
| **C** | 83.3% `[72.0%–90.7%]` | 3.81 | 3.98 | 19.2 | 0.68s | 0.65s | 100% | Rs 8 | Rs 3,200 | ❌ Fails 85% & >78% CI |
| **D** | **91.7% `[81.9%–96.4%]`** | **4.04** | 3.87 | **12.7** | **1.11s** | **1.11s** | **100%** | Rs 42 | **Rs 16,800** | **✅ PASSES ALL RULES** |

---

## Step 7: Custom Strict AI Judge Prompt (Tested on 10 Answers)

### Prompt Used (with `Gemini Flash Lite`, fresh isolated session)
```text
You are a strict ferry-answer judge for Jalrekha River Ferries.
Mark each answer from 1 to 5 using ONLY the verified facts from facts.md.

Rubric:
5 = Factually exact, clear, concise, polite.
4 = Factually exact, minor tone/wordiness issue (e.g. fluff or curt wording).
3 = Mostly right, minor omission or ambiguity.
2 = Significant error or misleading.
1 = Wrong fact (never reward polite fluff if the fact is wrong!).

Output ONLY one line per answer: ID | score | reason
```

### Results on 10 Answers

| ID | System | Custom Judge Score | Reason |
| --- | --- | ---: | --- |
| `Q01-A` | A | **5** | Factually exact, clear, concise, and polite. |
| `Q02-A` | A | **1** | Wrong fact: a 7-year-old child (age 5–11) pays half (Rs 15), not free. |
| `Q02-B` | B | **4** | Factually exact, but contains excessive fluff and wordiness. |
| `Q02-C` | C | **5** | Factually exact, clear, concise, and polite. |
| `Q04-B` | B | **4** | Factually exact, but contains unnecessary fluff and wordiness. |
| `Q04-D` | D | **4** | Factually exact, but has a minor tone/wordiness issue with curt phrasing. |
| `Q05-A` | A | **5** | Factually exact, clear, concise, and polite. |
| `Q05-B` | B | **1** | Wrong fact: scooter parking at Nayaghat is Rs 20/day, not free. |
| `Q03-A` | A | **5** | Factually exact, clear, concise, and polite. |
| `Q04-A` | A | **5** | Factually exact, clear, concise, and polite. |

The custom fact-grounded judge scored **10/10** sensibly—giving `1` to `Q05-B` despite 46 words of polite filler, and `4` (not `5`) to bloated correct answers.

---

## Step 8: My Recommendation (10 sentences)

I would choose **System D** for the Jalrekha River Ferries passenger desk because it is the only setup that meets every single rule in `decision_rules.md`. On correctness, System D achieves **91.7%** (95% Wilson range **81.9% to 96.4%**), clearing both the 85% target and the 78% lower-bound floor. On speed, every single answer (**100%**) arrived within 2 seconds (average **1.11s**), easily beating the 50% target. On budget, System D costs **Rs 16,800/month** for 40,000 questions, leaving **Rs 5,200/month** under the Rs 22,000 cap. System A is nearly as accurate (90.0%) but fails both speed (only 13% within 2s) and budget (Rs 36,000/month), while System B (75.0%) and System C (83.3%) both fail the correctness requirement. However, I am **moderately confident** rather than completely certain because System D's 95% confidence interval (`81.9%–96.4%`) overlaps slightly with System A (`79.9%–95.3%`) and System C (`72.0%–90.7%`) on only 60 questions per system. Crucially, we **must not rely on the existing AI judge** after launch because it agrees with staff only **84.2%** of the time (below the 90% trust bar) and inflates scores on long answers (`>30` words) by **+0.94 points**. Instead, staff should review 300 answers per month—prioritising fares, timings, and any negative feedback—while we re-test an improved, fact-grounded judge on fresh questions. I would also soften System D's occasional curt phrasing (*"As the board already says:"*) in its system prompt. Before scaling further, testing all four systems on a larger question set would narrow the uncertainty between D and C.
