# Task 3 Summary — Jalrekha River Ferries App Notifications

## Overview
- **Source templates audited & fixed:** 41 (40 original + duplicate `DLY-02` renamed to `DLY-05`)
- **Glossary terms:** 31 (after removing 2 duplicate/conflicting rows)
- **Model & interface:** Gemini Flash Lite (4 fresh isolated subagent batches of ~10 templates, plus 1 independent read-back subagent)
- **Date:** 2026-12-30
- **QA checker result:** **RESULT PASS** — `41 of 41` templates pass, `0` hard problems ([qa_report.md](./qa_report.md))
- **Mean edit rate (`ai_raw` → `final`):** **24.1%** (0 rows left identical to `ai_raw`)
- **Read-back verification:** 10 high-priority final notifications reviewed independently without the SMS — all 10 matched the original meaning (`meaning_match = yes`).

## Error Counts (from `review_sheet.csv`)

### By Category (worst error in the AI draft)
| Category | Count |
| --- | ---: |
| `accuracy` | 6 |
| `terminology` | 3 |
| `clarity` | 7 |
| `style` | 7 |
| `length` | 8 |
| `placeholder` | 0 |
| `none` | 10 |
| **Total** | **41** |

### By Severity
| Severity | Count |
| --- | ---: |
| `critical` | 0 |
| `major` | 9 |
| `minor` | 22 |
| `none` | 10 |
| **Total** | **41** |

## Three Worst AI Errors (and Why They Matter)
1. **`SUS-01` (accuracy, major):** The AI wrote *"Ferries on `{route_code}` are cancelled on `{date}` for river cleaning"* and dropped *"Please use another route."* Passengers reading only the notification knew ferries were cancelled, but not what to do next. Restored *"Use another route."*
2. **`DLY-02` & `DLY-05` (accuracy, major):** Both fog and heavy-rain delay drafts dropped *"up to"* before `{minutes} min late` (and `DLY-02` dropped *"Please plan extra time"*). Without *"up to"*, passengers could treat a maximum estimate as a guaranteed exact delay.
3. **`HLD-01` / `FAR-01` / `LST-01` (length, major):** Eight AI drafts exceeded the 80-character limit (peaking at 92 chars on `HLD-01` and `FAR-01`). On small phones, the tail of the message—such as *"Pay in 30 min"* or the pickup ghat/date—gets cut off.

*(Note: When we also tested a bare prompt without the glossary on 15 messages earlier, the AI produced an even worse **changed meaning** error on `RST-02`: `"No bikes today"` contradicting `"Bicycles only"`. Supplying the glossary in `prompt.md` eliminated placeholder and meaning-inversion errors across all 41 templates!)*

## Prompt Changes I Would Make Next Time
1. **Hard length counting hint:** Add a concrete example showing a 70-character notification vs. a 92-character one and instruct the model to rewrite any line over 78 characters before returning it.
2. **Explicit qualifier rule:** Tell the model never to drop range words like *"up to"*, time anchors like *"today"*, or action clauses like *"Use another route"*.
3. **Require `60+` alone:** Explicitly state *"write `60+` instead of `senior citizen` or `senior`"* so the model does not include both.

## One New Check I Would Add to `tools/check_sms.py`
- **Action / qualifier preservation check:** Flag notifications where the source SMS contains an upper-bound qualifier (`up to`, `at least`, `before`, `after`) or a core time word (`today`, `tomorrow`) that disappears in `final`—catching subtle accuracy drops like `DLY-02` and `SUS-02` automatically.

## Deliverables Included
1. `source/sms_templates_en_fixed.csv` — 41 clean, repaired templates
2. `source_issues.csv` — 9 SMS issues + 2 glossary issues logged with reasons and fixes
3. `glossary_filled.csv` — 31 deduplicated terms with `target` filled for every `same`/`plain` row
4. `prompt.md` — full reusable prompt with model, interface, date, rules, and glossary
5. `notifications.csv` — all 41 rows with untouched `ai_raw`, edited `final`, and `notes`
6. `qa_report.md` — checker output showing **RESULT PASS** (`41 of 41`, `0` hard problems, `24.1%` mean edit rate)
7. `review_sheet.csv` — error category & severity for all 41 rows + 10 independent read-backs
8. `SUMMARY.md` — this summary

*Optional next step:* Run `reader_test.md` in person by showing 10 final notifications on a phone to 5 people who do not know the project, asking *"What would you do now?"*, and noting any slow or wrong answers.
