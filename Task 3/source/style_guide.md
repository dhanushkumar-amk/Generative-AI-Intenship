# Jalrekha style guide for app notifications (fictional organisation)

Version 2.0 · Passenger communications team, Jalrekha River Ferries (fictional)

## Who reads our notifications

Daily commuters, students, traders carrying goods, and older passengers. Many have phones with small screens. Most read the text once, often while walking to the ghat. Every notification must answer: **what changed, where, when, and what should I do?**

## Voice

- Polite and plain. Simple English that a 12-year-old understands.
- Use the words people say at the ghat. Avoid office words: "late", not "delayed".
- Short sentences. No idioms, no jokes, no exclamation marks.
- "Sorry" and "thank you" are welcome, but cut them first if the text is too long.

## Fixed rules

1. **No brand name.** The phone shows the name of the app above every notification, so leave out `Jalrekha:`.
2. **Placeholders.** Copy every `{placeholder}` exactly, braces included. Never change the word inside the braces. You may move a placeholder. The system fills them with values such as `Teenmohana Ghat` or `MV Shalik`.
3. **Numbers.** Keep every number and time from the SMS. Times are 24-hour `HH:MM`.
4. **Money.** Write `₹` directly before the amount, for example `₹{fare}`.
5. **No emoji.** Some phones cannot show them, and screen readers read them aloud.
6. **Words.** Follow the glossary. `keep`: write it exactly like that. `same`: always use this one word for this thing. `plain`: replace the difficult word with your easier wording. `leave_out`: do not write it. If the glossary is wrong or has two answers for one term, fix it, use one answer everywhere, and record your decision.
7. **It is not an SMS.** Passengers read it in the app. They cannot reply to it.

## Length limit

- At most **80 characters** as you write it, with the placeholders and their braces.
- Real values can be longer than the placeholder. So the checker also fills each placeholder with its **longest** sample value from `placeholder_samples.json`. The result may have at most **100 characters**, because phones cut off longer texts.

To shorten: remove filler words first, then the "sorry" or "thank you" line. Never remove what changed, where, when, or what the passenger must do.

## When the SMS is wrong

The SMS templates were written by different people over several years. If a template is broken, unclear or contradicts itself, do not copy the problem into your notification. Repair the SMS in a copy of the file first, record the problem and your fix, then rewrite the repaired version.
