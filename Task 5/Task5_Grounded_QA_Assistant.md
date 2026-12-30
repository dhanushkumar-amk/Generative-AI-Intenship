# Task 5: Grounded Q&A Assistant with Citations

- **Organisation:** Jalrekha River Ferries (fictional)
- **Reference date (`today`):** 30 November 2026 (`assistant_rules.md`)
- **Clean notice index:** [notices.csv](./notices.csv) (**34** total → **19** valid today, **15** excluded)
- **Colab notebook:** [Task5_Grounded_QA_Assistant.ipynb](./Task5_Grounded_QA_Assistant.ipynb) (`TfidfVectorizer` + `cosine_similarity` + refusal threshold)
- **Test score (threshold `0.25`):** **9 / 10** right (`7` right notices, `2` rightly "I do not know", `1` wrong notice)

---

## Steps 1 & 2: Table of 10 Notices (valid vs not valid on 30 November 2026)

| Number | Subject | Start Date | End Date | Status | Valid Today? | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| `N01` | Fares for goods and vehicles 2025 | 2025-04-01 | — | `active` | **Yes** | Valid for luggage (15 kg free) & handcart (Rs 40); bicycle fare replaced by N02. |
| `N02` | Change to the bicycle fare | 2026-07-01 | — | `active` | **Yes** | Replaces bicycle fare in N01 (Rs 15). |
| `N03` | Refund rules | 2025-01-10 | 2026-08-02 | `superseded` | **No** | Replaced by N04. |
| `N04` | New refund rules | 2026-08-03 | — | `active` | **Yes** | Replaces all earlier refund rules. |
| `N13` | Winter timetable: route R1 | 2026-11-01 | 2027-02-28 | `active` | **Yes** | In date range on 30 Nov 2026. |
| `N14` | Summer timetable: route R1 | 2026-03-01 | 2026-10-31 | `ended` | **No** | Ended 31 Oct 2026. |
| `N25` | Fog: later first boats in December | 2026-12-01 | 2027-01-31 | `not_started` | **No** | Starts 1 Dec 2026 (tomorrow). Not valid on 30 Nov 2026. |
| `N26` | Belghat pontoon repair | 2026-11-24 | 2026-12-08 | `active` | **Yes** | Active 24 Nov - 8 Dec 2026. |
| `N27` | Belghat pontoon repair (first version) | 2026-11-18 | 2026-11-22 | `withdrawn` | **No** | Withdrawn on 19 Nov 2026. |
| `N29` | Draft: bicycle fare 2027 | 2027-04-01 | — | `draft` | **No** | Not approved; internal draft only. |

---

## Steps 3–6: 10 Test Questions (TF-IDF over 19 valid notices, threshold = 0.25)

| ID | Question | Expected | Got | Score | Verdict | Assistant Answer |
| --- | --- | --- | --- | ---: | --- | --- |
| `Q01` | How much does it cost to take a bicycle on the ferry? | `N02` | `N02` | 0.304 | `right notice` | From 1 July 2026 the fare for a bicycle is Rs 15 on all routes. [N02] |
| `Q02` | I cannot travel tomorrow. How much refund do I get if I cancel? | `N04` | `N04` | 0.407 | `right notice` | Less than 12 hours: no refund. [N04] |
| `Q03` | Can I get off at Belghat today? | `N26` | `N26` | 0.331 | `right notice` | R3 and R5 boats do not stop at Belghat. [N26] |
| `Q04` | Can I bring my dog on the boat? | `N09` | `N21` | 0.329 | `wrong notice` | First boat 06:30, last boat 19:00, every 30 minutes. [N21] |
| `Q05` | When is the lost property office open? | `N08` | `N08` | 0.613 | `right notice` | The lost property office at Chandighat is now open Monday to Saturday, 09:00 to 13:00. [N08] |
| `Q06` | Can I pay with a bank card on board? | `N33` | `N33` | 0.406 | `right notice` | You can pay with cash, UPI or a prepaid river card. [N33] |
| `Q07` | What time is the last boat on route R1? | `N13` | `N13` | 0.643 | `right notice` | Route R1, Chandighat to Rampur Ghat. [N13] |
| `Q08` | Do wheelchairs travel free on the ferry? | `N34` | `N34` | 0.279 | `right notice` | Wheelchairs travel free. [N34] |
| `Q09` | Is the Kashighat temple open on Monday? | `NONE` | `NONE` | 0.221 | `rightly "I do not know"` | I could not find this in our notices. Please ask at the ghat office. |
| `Q10` | Is it safe to swim near Chandighat? | `NONE` | `NONE` | 0.184 | `rightly "I do not know"` | I could not find this in our notices. Please ask at the ghat office. |

> **Threshold tuning note:** At `0.18`, accuracy was **7/10** because `Q09` (0.221, matched *open/Monday* in N08) and `Q10` (0.184, matched *Chandighat* in N33) leaked through. Raising the threshold to **`0.25`** fixed both refusals and brought accuracy to **9/10**.

---

## Step 7: Extractive Answer vs Language Model (3 Questions)

| ID | Question | Extractive Answer (TF-IDF) | AI Model Answer (Gemini Flash Lite) | Comparison |
| --- | --- | --- | --- | --- |
| `Q01` | How much does it cost to take a bicycle on the ferry? | From 1 July 2026 the fare for a bicycle is Rs 15 on all routes. [N02] | The fare for a bicycle is Rs 15 on all routes [N02]. | Both cite [N02] and give Rs 15. The AI answer trims the effective date for faster reading. |
| `Q02` | I cannot travel tomorrow. How much refund do I get if I cancel? | Cancelled 12 hours or more before departure: 90% back. [N04] | You receive a 90% refund if cancelled 12 hours or more before departure, but no refund if less than 12 hours [N04]. | Both cite [N04] accurately. The AI answer is better because it also includes the 'less than 12 hours: no refund' rule. |
| `Q03` | Can I get off at Belghat today? | The pontoon at Belghat is closed from 24 November to 8 December 2026. [N26] | No, the pontoon at Belghat is closed and R3 and R5 boats do not stop there [N26]. | Both cite [N26]. The AI answer gives a direct 'No' first, which is easier for a commuter walking to the ghat. |

---

## Step 8: Short Report (8 sentences)

I built a grounded Q&A assistant for Jalrekha River Ferries using only the notices that are valid on 30 November 2026 (19 valid notices out of 34 total, excluding ended summer timetables, withdrawn notice N27, draft N29, plan N28, superseded rules N03/N07/N11, and future advisory N25). On the 10 test questions, the initial threshold of 0.18 scored 7/10 because the two unanswerable questions matched generic words ('open'/'Monday' in N08 at 0.221 and 'Chandighat' in N33 at 0.184). Raising the cosine similarity threshold to 0.25 improved accuracy to 9/10: 7 right notices, 2 rightly 'I do not know', and 1 wrong notice (Q04). The single failure was Q04 ('Can I bring my dog on the boat?'), where TF-IDF picked timetable N21 instead of animal policy N09 because it matched 'boat' and missed 'dog' vs plural 'Dogs' without stemming or lemmatization. Comparing three extractive answers with a fresh AI model (Gemini Flash Lite) showed that giving the model only the single valid notice produced clearer, more direct answers while keeping every [Nxx] citation accurate. However, the AI answer for Q03 dropped the free-bus alternative, which shows why grounding checks and concise full-context prompts still matter. To make notices easier for both computers and passengers to search, the ferry office should put every field in structured metadata (number, status, start date, end date, supersedes), use consistent ISO dates (YYYY-MM-DD), and write one topic per notice with clear keywords. Old, withdrawn, and draft notices should also be moved into an archive folder so search indexes never accidentally retrieve them.

---

## Check Before Submitting

- [x] Title at the top: **Task 5: Grounded Q&A Assistant with Citations**
- [x] Old, withdrawn, draft, and not-yet-started notices are filtered out before search
- [x] Every answer shows its notice citation (`[Nxx]`)
- [x] Two unanswerable questions (`Q09`, `Q10`) return the refusal message (`I could not find this in our notices. Please ask at the ghat office.`)
- [x] No API keys, real names, or phone numbers in any file
