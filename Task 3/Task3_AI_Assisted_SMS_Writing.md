# Task 3: AI-Assisted SMS Writing

**Organisation:** Jalrekha River Ferries (fictional)  
**AI Model & Interface:** Gemini Flash Lite (fresh isolated subagent session, no style guide/glossary supplied)  
**Date:** 2026-12-30  
**Ready-to-upload sheet:** [Task3_AI_Assisted_SMS_Writing.csv](./Task3_AI_Assisted_SMS_Writing.csv) (UTF-8 CSV with BOM — imports cleanly into Google Sheets with `₹` preserved)

---

## Step 1: What must never change in a message?

In every message, these items must never change or be lost: (1) all `{placeholder}` tokens exactly as written (including curly braces), (2) every number, time (24-hour HH:MM), and money amount (written with ₹ directly before the amount, e.g., ₹{fare}), (3) the core meaning and facts—what changed, where, when, and what the passenger should do, and (4) consistent terms from the glossary (one word per concept, e.g., ferry, jetty, ghat, hold, ticket counter).

---

## Step 3: Reusable Prompt

```text
Rewrite each of the 15 ferry SMS messages below as a short app notification.

Rules:
- Use simple, polite English that is easy to read quickly.
- Each notification must be at most 80 characters long.
- Keep all words in curly brackets, like {time} or {ghat}, exactly as they are. Do not remove, rename, or replace them.
- Return a plain list matching each ID (for example: DLY-01: ...). Do not add extra explanations.

Messages:
1. DLY-01: Jalrekha: The {time} ferry on {route_code} from {ghat} is delayed by {minutes} min due to fog. Sorry for the wait.
2. DLY-03: Jalrekha: {vessel} is running late. The {time} ferry from {ghat} will now leave at {new_time}.
3. DLY-04: Jalrekha: Your ferry on {route_code} is back on time. Expected departure from {ghat}: {time}.
4. SUS-01: Jalrekha: Ferries on {route_code} are suspended on {date} for dredging work. Please use another route.
5. SUS-02: Jalrekha: The {time} ferry from {ghat} is cancelled today. Your ticket is valid on the next ferry.
6. SUS-04: Jalrekha: Ferries from {ghat} stop at {time} today for crowd control at the fair. Plan your return early.
7. RST-01: Jalrekha: Low water at {ghat}. Two-wheelers are not carried on {route_code} until {date}.
8. RST-02: Jalrekha: Bicycles only on the {time} ferry from {ghat}. No two-wheelers on this trip.
9. HLD-02: Jalrekha: Your hold {hold_code} ends in 10 min. Pay at the ticket counter or by UPI to keep your seats.
10. HLD-04: Jalrekha: Hold {hold_code} is paid. Show this SMS at the jetty before {time}.
11. PAS-01: Jalrekha: Your monthly pass {pass_id} expires on {date}. Renew it at any ticket counter.
12. PAS-02: Jalrekha: Monthly pass {pass_id} renewed till {date}. Amount paid: Rs {amount}.
13. FAR-04: Jalrekha: A night surcharge of Rs 5 per passenger applies on ferries at or after 19:00.
14. LST-01: Jalrekha: An item matching your report was found on {vessel}. Collect it from the ticket counter at {ghat} by {date}.
15. TMT-02: Jalrekha: Tomorrow ({date}) the {time} ferry from {ghat} will leave from Jetty 2.
```

---

## Steps 2, 4 & 5: 15 Messages, AI Drafts, Final Versions, and Mistake Types

| ID | Original SMS | AI Raw Version | AI Chars | Final Version | Final Chars | Filled Chars (max 100) | Mistake Type | Notes |
| --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| `DLY-01` | Jalrekha: The {time} ferry on {route_code} from {ghat} is delayed by {minutes} min due to fog. Sorry for the wait. | {route_code} {time} ferry from {ghat} delayed by {minutes}m due to fog. Sorry! | 78 | {time} ferry {route_code} from {ghat} is {minutes} min late due to fog. | 71 | 62 | `unclear word` | Used formal 'delayed', unclear 'm' for min, and '!'. Fixed to 'late', 'min', and no '!'. |
| `DLY-03` | Jalrekha: {vessel} is running late. The {time} ferry from {ghat} will now leave at {new_time}. | {vessel} late. {time} ferry from {ghat} departs at {new_time}. | 62 | {vessel} late. {time} ferry from {ghat} now leaves at {new_time}. | 65 | 74 | `unclear word` | Used office word 'departs' and dropped 'now'. Changed to 'now leaves'. |
| `DLY-04` | Jalrekha: Your ferry on {route_code} is back on time. Expected departure from {ghat}: {time}. | {route_code} ferry on time. {ghat} departure: {time}. | 53 | {route_code} ferry is back on time. Leaves {ghat} at {time}. | 60 | 58 | `unclear word` | Used office word 'departure' and dropped 'back'. Rewrote in plain English. |
| `SUS-01` | Jalrekha: Ferries on {route_code} are suspended on {date} for dredging work. Please use another route. | {route_code} ferries suspended on {date} for dredging. | 54 | No {route_code} ferries on {date} (river cleaning). Use another route. | 70 | 64 | `missing fact` | Dropped 'use another route' and kept 'suspended' and 'dredging'. Fixed wording and action. |
| `SUS-02` | Jalrekha: The {time} ferry from {ghat} is cancelled today. Your ticket is valid on the next ferry. | {time} ferry from {ghat} cancelled. Ticket valid next ferry. | 60 | {time} ferry from {ghat} cancelled today. Use ticket on next ferry. | 67 | 75 | `missing fact` | Dropped 'today' and used clipped grammar. Restored 'today' and clear action. |
| `SUS-04` | Jalrekha: Ferries from {ghat} stop at {time} today for crowd control at the fair. Plan your return early. | {ghat} ferries stop at {time} for fair crowd control. | 53 | Ferries from {ghat} stop {time} today (fair crowd). Plan return early. | 70 | 78 | `missing fact` | Dropped 'today' and 'plan your return early'. Restored both and simplified 'crowd control'. |
| `RST-01` | Jalrekha: Low water at {ghat}. Two-wheelers are not carried on {route_code} until {date}. | Low water at {ghat}. No two-wheelers on {route_code} till {date}. | 65 | Low water at {ghat}. No two-wheelers on {route_code} until {date}. | 66 | 69 | `no mistake` | Accurate, clear, and within length. Only changed 'till' to 'until' for polish. |
| `RST-02` | Jalrekha: Bicycles only on the {time} ferry from {ghat}. No two-wheelers on this trip. | Bicycles only on {time} ferry from {ghat}. No bikes today. | 58 | Bicycles only on {time} ferry from {ghat}. No two-wheelers on this trip. | 72 | 80 | `changed meaning` | Wrote 'No bikes today', which contradicts 'Bicycles only' and changed 'this trip' to 'today'. |
| `HLD-02` | Jalrekha: Your hold {hold_code} ends in 10 min. Pay at the ticket counter or by UPI to keep your seats. | Hold {hold_code} expires in 10m. Pay to keep seats. | 51 | Hold {hold_code} ends in 10 min. Pay at ticket counter or UPI to keep seats. | 76 | 71 | `missing fact` | Dropped how/where to pay (ticket counter or UPI) and used 'expires'/'10m'. Fixed all three. |
| `HLD-04` | Jalrekha: Hold {hold_code} is paid. Show this SMS at the jetty before {time}. | Hold {hold_code} paid. Show SMS at jetty before {time}. | 55 | Hold {hold_code} is paid. Show this message at the jetty before {time}. | 71 | 65 | `unclear word` | Kept 'SMS', which is wrong in an app notification. Changed to 'this message'. |
| `PAS-01` | Jalrekha: Your monthly pass {pass_id} expires on {date}. Renew it at any ticket counter. | Monthly pass {pass_id} expires {date}. Please renew. | 52 | Monthly pass {pass_id} ends {date}. Renew at any ticket counter. | 64 | 74 | `missing fact` | Dropped where to renew (ticket counter) and used 'expires'. Fixed to 'ends' and location. |
| `PAS-02` | Jalrekha: Monthly pass {pass_id} renewed till {date}. Amount paid: Rs {amount}. | Pass {pass_id} renewed till {date}. Paid: Rs {amount}. | 54 | Monthly pass {pass_id} renewed until {date}. Paid: ₹{amount}. | 61 | 68 | `unclear word` | Used 'Rs {amount}' instead of '₹{amount}' and dropped 'Monthly'. Fixed both. |
| `FAR-04` | Jalrekha: A night surcharge of Rs 5 per passenger applies on ferries at or after 19:00. | Night surcharge Rs 5/passenger applies at/after 19:00. | 54 | Extra ₹5 per passenger on ferries at or after 19:00. | 52 | 52 | `unclear word` | Used office jargon 'surcharge', 'Rs 5', and slashes. Rewrote plainly with '₹5'. |
| `LST-01` | Jalrekha: An item matching your report was found on {vessel}. Collect it from the ticket counter at {ghat} by {date}. | Item found on {vessel}. Collect at {ghat} by {date}. | 52 | Your item found on {vessel}. Collect at {ghat} ticket counter by {date}. | 72 | 91 | `missing fact` | Dropped 'ticket counter' (exact pickup place) and 'matching your report'. Restored pickup place. |
| `TMT-02` | Jalrekha: Tomorrow ({date}) the {time} ferry from {ghat} will leave from Jetty 2. | Tomorrow ({date}), {time} ferry from {ghat} leaves Jetty 2. | 59 | Tomorrow ({date}), {time} ferry from {ghat} leaves from Jetty 2. | 64 | 76 | `no mistake` | Accurate, clear, all placeholders kept, and within length. Added 'from' for smoother reading. |

### Mistake Count Summary

| Mistake Type | Count |
| --- | ---: |
| `changed meaning` | 1 |
| `missing fact` | 6 |
| `unclear word` | 6 |
| `too long` | 0 |
| `no mistake` | 2 |

---

## Step 6: What I Found

Across the 15 drafts, the most frequent mistakes were unclear word (6 messages) and missing fact (6 messages), followed by changed meaning (1 message) and no mistake (2 messages), while none exceeded the 80-character limit. When trying to stay short, the AI often dropped the passenger action or exact location, such as removing 'use another route' (SUS-01), 'ticket counter or UPI' (HLD-02), and 'ticket counter' for lost-and-found pickup (LST-01). It also kept formal or channel-wrong words like 'delayed', 'departs', 'dredging', 'surcharge', 'Rs', and 'SMS' instead of plain app wording. The single most dangerous error was RST-02, where it shortened 'No two-wheelers on this trip' to 'No bikes today', which contradicts 'Bicycles only' and changes the timeframe. To fix this in my prompt, I would add a glossary of preferred plain words (for example: late, ends, river cleaning, extra, message, and ₹ before amounts) and require every notification to keep all four facts: what changed, where, when, and what to do. I would also explicitly forbid exclamation marks, brand prefixes like 'Jalrekha:', and ambiguous words like 'bike', and ask the model to prioritize clarity over extra politeness.

---

## Submission Checklist

- [x] Title at the top: **Task 3: AI-Assisted SMS Writing**
- [x] 15 messages with both `ai_raw` and `final` versions
- [x] All `{placeholders}` unchanged (verified programmatically)
- [x] All `final` notifications are ≤ 80 chars raw AND ≤ 100 chars when longest sample values fill in
- [x] Reusable prompt included so anyone can try it again
- [x] Mistake type named for every message (`changed meaning`, `missing fact`, `unclear word`, `too long`, or `no mistake`)
- [x] 5 to 8 sentence reflection on common mistakes and prompt improvements
- [x] No real names, phone numbers, or API keys included
