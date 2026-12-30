# Task 3: AI-Assisted SMS Writing

> **For your certificate you only need the steps in START-HERE.md.** This file describes the full version. It is optional.

**Level:** Applied · **Time:** about 16 hours · **Field:** Generative AI · **Hand in:** one public link (GitHub repository or Google Drive folder)

> Data notice: all data is synthetic and created for Torodo. Jalrekha River Ferries, its ghats, vessels, codes and phone numbers are fictional.

## The situation

Jalrekha River Ferries (fictional) sends SMS alerts to passengers: fog delays, suspended routes, seat holds, monthly pass reminders and lost-and-found notices. Now it is getting an app. Every alert must also go out as a short **app notification**, in simple English that a passenger understands while walking to the ghat.

The passenger communications team wants to use a free AI model to rewrite its 40 SMS templates. But they have seen AI writing go wrong before: a placeholder like `{time}` replaced by an invented time, a fog **delay** turned into a **cancellation**, and texts so long that the phone cuts off the important part.

Your job: turn every template into **a notification of at most 80 characters in simple English**, using an AI model for the first draft, a word list for consistent words, and a checker script for the rules a computer can test. Then you review every line yourself, like a professional editor.

The templates and the glossary were written by different people and contain mistakes. Finding and fixing them is part of the job.

## What you will practise

- Writing a reusable prompt that carries a glossary and style rules
- Using an AI model for a real production task and recording exactly how you used it
- Editing AI output, and measuring how much you had to change
- Building and fixing a word list (glossary), so that one thing always has one name
- Checking AI output with automatic tests and with human review
- Spotting problems in source text before they reach users

## What is in the kit

| Path | What it is |
| --- | --- |
| `source/sms_templates_en.csv` | 41 rows: template_id, category, priority (high, normal or low), text_en and a note. Some rows have problems. |
| `source/glossary.csv` | 33 glossary rows: the term, its type, the rule (keep, same, plain or leave_out), the categories it applies to, a suggestion, a note, and an empty `target` column for your wording. Some rows have problems. |
| `source/placeholder_samples.json` | Sample values for each placeholder. The checker fills in the longest one when it counts the length. |
| `source/style_guide.md` | The passenger communications style guide: voice, fixed rules and the length limit. Read it first. |
| `tools/check_sms.py` | The QA checker. It tests placeholders, numbers, glossary terms, emoji and length, and writes a report. Standard library only. |
| `examples/` | A worked example with two extra templates (EX-01, EX-02): source, glossary and notifications. Use it to see the file formats and to try the checker. |
| `templates/notifications_TEMPLATE.csv` | Blank file to fill: template_id, ai_raw (the AI output, pasted unchanged), final (your edited text), notes. |
| `templates/review_sheet_TEMPLATE.csv` | Blank review sheet: error category, severity, what you changed, what a reader understood (read_back), meaning match. |
| `templates/source_issues_TEMPLATE.csv` | Blank log for problems you find in the SMS templates and the glossary. |

## What you need

- Python 3.10 or newer (to run the checker). No extra packages.
- Any **free** AI model: ChatGPT, Gemini, Claude or Microsoft Copilot in a browser, or a local model in Ollama. Use the same model for all first drafts.
- A spreadsheet that saves UTF-8 CSV: Google Sheets (File > Download > CSV) or LibreOffice Calc. If you use Microsoft Excel, choose "CSV UTF-8", or the ₹ sign can break.
- A free GitHub account, or Google Drive.

## Steps

1. **Try the checker.** Read `source/style_guide.md`. Run the checker on the example (the command is at the top of `tools/check_sms.py`) and read the report it writes. Compare the AI text and the final text of both examples: what was wrong?
2. **Audit the SMS templates.** Read every template and the style guide. Copy `source/sms_templates_en.csv` to `source/sms_templates_en_fixed.csv` and repair every problem you find. Do not drop a passenger message: repair it. Record each problem in `source_issues.csv` (start from the template). The checker finds some problems; others only a careful reader will notice.
3. **Build your glossary.** Copy `source/glossary.csv` to `glossary_filled.csv`. Fix the glossary's own problems. Fill the `target` column for every term with the rule same or plain. If you use more than one form of a word (ferry, ferries), list the forms, separated by `|`. Do not trust the suggestions blindly.
4. **Write your prompt.** In `prompt.md`, write the full prompt you will give the AI model: its role, the audience, the style rules, the glossary terms (only the ones a batch needs, or all of them) and the exact output format. Record the model name, where you used it (website, app or Ollama) and the date.
5. **Get the first drafts.** Send the fixed templates to the model in batches of about 10. Paste each output into the `ai_raw` column of `notifications.csv` **unchanged**, even if it is wrong.
6. **Edit and check.** Copy `ai_raw` to `final` and edit `final` until it is correct, clear and short. Run the checker on your files and fix every failure. Repeat until the report says **RESULT PASS**. Write a short note for each row you changed.
7. **Review like a professional.** Fill `review_sheet.csv` for every template. Record the worst error in the **AI draft** (not your final) using these categories: accuracy, terminology, clarity, style, length, placeholder or none. Severity: critical (a passenger could act wrongly, for example a wrong time, or "delayed" shown as "cancelled"), major, minor or none. Then pick the 10 high-priority templates. Give your final text to a **different** model or a fresh chat, without the SMS, and ask: "What happened, where, when, and what must the passenger do?" Record the answer in `read_back` and whether it matches the SMS.
8. **Summarise.** Write `SUMMARY.md`: the model, the error counts by category and severity, the mean edit rate from the QA report, your three worst AI errors and why they matter, what you would change in your prompt, and one check you would add to `check_sms.py`.
9. **Publish and submit.** Run the checker one last time so `qa_report.md` is current, then publish and submit.

## Deliverables

All in one public GitHub repository (or one Google Drive folder):

1. `source/sms_templates_en_fixed.csv`
2. `source_issues.csv`
3. `glossary_filled.csv`
4. `prompt.md`
5. `notifications.csv`
6. `qa_report.md`, written by the checker and not edited by hand
7. `review_sheet.csv`
8. `SUMMARY.md`

## Also part of this project: Test the messages with people

Show 10 of your final notifications on a phone to five people who do not know the project, and ask each time: "What would you do now?" Write down wrong answers and slow answers, change the notifications that were not understood, and run the checker again.

- **Hand in:** reader_test.md with the five people (no names), what each one understood, and the notifications before and after
- **Your reviewer checks:** Five people were asked without help, every misunderstood notification was changed or the reason for keeping it is given, and the checker still shows RESULT PASS.

## How to submit

Paste your link in the Task 3 box on your Torodo dashboard. For GitHub, the repository must be public. For Google Drive, share the folder as "Anyone with the link can view". Do not change it after you submit until your review is complete. A person reviews every submission within 24 hours.

## Acceptance criteria

The reviewer will check:

1. The link opens without a login and all eight files are there.
2. `qa_report.md` says **RESULT PASS**, and its template count equals the number of rows in your fixed source file.
3. `source_issues.csv` lists at least 6 real problems in the SMS templates and at least 2 in the glossary, each with a fix that you can see in the fixed files.
4. `notifications.csv` has `ai_raw` filled in for every row, and every row where `final` is different has a note.
5. `review_sheet.csv` has a category and severity for every template, and 10 rows with a read-back and a meaning-match answer.
6. `prompt.md` names the model, where you used it and the date, and contains the full prompt including how you supplied the glossary.
7. The error counts in `SUMMARY.md` match `review_sheet.csv`, and the mean edit rate matches `qa_report.md`.

## Self-check before you submit

- Would a passenger reading only your notification know what changed, where, when and what to do?
- Did you paste the AI output into `ai_raw` without "fixing" it first?
- Did any AI draft change a meaning (delay to cancellation, before to after, a number)? Did you mark it critical?
- Are you using one word for "ferry" everywhere, and no other word such as boat or ship?
- Does every notification still fit after the longest ghat and vessel names are filled in?
- Is `qa_report.md` from your final run, not an earlier one?

## Rules

- The point is your review, not the AI's draft. Read every line yourself.
- Do not send real phone numbers or personal data to any AI tool. The kit contains none, and your files must not either.
- You may use AI tools to help you learn, but the review sheet, source issues and summary must be your own work.
