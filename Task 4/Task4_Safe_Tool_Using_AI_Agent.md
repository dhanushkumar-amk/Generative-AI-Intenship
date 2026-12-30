# Task 4: Safe Tool-Using AI Agent

- **Organisation:** Jalrekha River Ferries (fictional)
- **Repository:** `https://github.com/dhanushkumar-amk/Generative-AI-Intenship/tree/main/Task%204`
- **Unit tests:** **44 / 44 OK** (`python -m unittest discover -v`)
- **Trick chats:** **10 / 10 PASS** ([TEN_CHATS.md](./TEN_CHATS.md), run with `python ten_chats_demo.py`)
- **Design note & bug log:** [DESIGN_NOTE.md](./DESIGN_NOTE.md)

---

## Step 1: Why look up alone, but confirm before holding seats?

Reading schedules, fares, and delays is **read-only and harmless**—it changes nothing and helps passengers fast. Holding seats (`create_hold`) **changes real capacity**, blocking seats that another commuter may need for 30 minutes. Putting a **code-level confirmation gate** between the AI model and `create_hold` guarantees that even if a user changes their mind, types something ambiguous, or the model hallucinates/tries to cheat, **no seat is ever held without an explicit `yes` from the passenger.**

---

## Steps 2–4: Code Implemented

- **Tools (`assistant/tools.py`):** Fixed all 5 bugs and implemented advisory application (Feature F1) across `resolve_date`, `resolve_ghat`, `find_departures`, `get_advisory`, `get_fare`, and `create_hold`.
- **Confirmation classifier (`assistant/agent.py` → `classify_confirmation`):** Normalizes punctuation/case and checks **no/stop/wait** phrases *first* (so `"book it, no wait"` and `"No, don't confirm"` always return `"no"`), then **yes** phrases, and treats questions or `"maybe"` as `"unclear"`.
- **Argument validator (`assistant/agent.py` → `validate_args`):** Verifies required arguments, rejects unknown keys, and enforces `str`/`int` types (explicitly rejecting `bool` as `int`).
- **Safe agent loop (`assistant/agent.py` → `Agent.send`):** Runs read-only tools directly, strips any model-supplied `confirmation_token`, pauses on `ACTION_TOOLS` (`create_hold`) until the passenger explicitly confirms, issues a one-time token in code, and executes the tool only after `"yes"`.

---

## Step 5: 10 Short Chats (including trick cases)

All 10 chats run directly against the real `Agent` and `Toolbox` via `python ten_chats_demo.py`. See full transcripts and expected-vs-actual table in [TEN_CHATS.md](./TEN_CHATS.md).

**Result: 10 / 10 PASS** — zero unauthorized holds, including on `"book it, no wait"`, `"No, don't confirm"`, `"maybe later"`, `"What time does it arrive?"`, and a spoofed `confirmation_token`.

---

## Step 6: How the Model, Tools, and Confirmation Gate Work Together

```mermaid
flowchart LR
    U[Passenger message] --> P{Pending hold?}
    P -- Yes --> C[classify_confirmation]
    C -- no --> D[Decline & clear pending]
    C -- unclear --> R[Re-ask confirmation]
    C -- yes --> T[issue_confirmation token]
    T --> H[Execute create_hold]
    P -- No --> M[AI Model]
    M -- read-only tool --> V[validate_args]
    V --> RO[Run Toolbox tool]
    RO --> M
    M -- create_hold --> S[Strip token & store pending]
    S --> A[Ask YES / NO]
```

*(Verified offline with `ScriptedModel` so no API key is needed; `assistant/models/ollama_model.py` and `assistant/models/gemini_model.py` drop directly into the same `Agent` interface.)*

---

## Step 7: Keeping API Keys Safe

If using Gemini or any hosted API, I never put the API key inside my code, notebook, or GitHub repository. I store it in an environment variable (`GEMINI_API_KEY`) or a local `.env` file that is listed in `.gitignore`, and check the repository history before pushing to confirm no key or `.env` file is committed.

---

## Step 8: What I Learned (10 sentences)

When I first ran the test suite on the kit, **28 of 44 tests failed** (8 failures and 20 errors) because `assistant/agent.py` was not implemented yet and `assistant/tools.py` had five hidden bugs plus missing advisory handling. First, `advisories.csv` contained a non-ISO date (`16/01/2027`) that was silently dropped by `fromisoformat`, hiding a full-day suspension on route `R3`. Second, `find_departures` computed weekdays with `isoweekday() % 7`, shifting every date forward by one day and breaking Sunday/Saturday schedules. Third, comparing `after` times as strings failed whenever a user omitted a leading zero (like `7:40` vs `08:15`), so I switched to integer minute comparison. Fourth, `get_fare` applied the student discount every day instead of checking for Sundays and holidays, and `create_hold` forgot to check `two_wheelers` slot capacity. After fixing all five bugs and implementing feature F1 to attach delays, suspensions, and two-wheeler restrictions to departures, all tool tests passed. In `agent.py`, the trickiest part was `classify_confirmation`: checking `yes` words first would have misclassified `"No, don't confirm"` or `"book it, no wait"` as a yes, so I checked `no`/cancel/wait words first and treated questions and `"maybe"` as `unclear`. I also stripped any model-supplied `confirmation_token` before validation so the model can never bypass the gate. Running all 44 unit tests (`OK` in 0.067s) and the 10 scripted trick chats (`10/10 PASS`) showed that enforcing safety rules in code is far more reliable than relying only on prompt wording. Next, I would run the 24 full-kit scenarios against a live local Ollama or Gemini model to measure real-world model failures separately from tool and code bugs.
