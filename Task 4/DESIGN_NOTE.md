# Design note: ferry trip assistant

## 1. Summary

I repaired the Jalrekha River Ferries tool library (`assistant/tools.py`), implemented the confirmation classifier, argument validator, and tool-calling agent loop with a code-level confirmation gate (`assistant/agent.py`), and added a 10-chat safety test suite (`ten_chats_demo.py`). All **44 / 44 unit tests** pass (`OK` in `0.067s`), and all **10 / 10 trick-chat tests** pass with **0 gate violations**. Because no live Ollama daemon or Gemini API key is configured in this environment, the tests and 10-chat verification ran with the kit's deterministic `ScriptedModel`.

## 2. Model and setup

| Item | Your answer |
| --- | --- |
| Backend (ollama or gemini) | `ScriptedModel` (offline deterministic test adapter; `ollama_model.py` and `gemini_model.py` ready to plug in) |
| Exact model name | `ScriptedModel` (unit tests & 10-chat harness) |
| Temperature | N/A (deterministic) |
| Laptop (CPU, RAM) or "API" | Local Windows 11 laptop, Python 3.11.9 |
| Average seconds per scenario | 0.0015s per unit test (`44 tests in 0.067s`) |
| Date of your final run | 2026-12-30 |

## 3. Bug log

| # | Function | What went wrong | Cause | Your fix | Test that now passes |
| --- | --- | --- | --- | --- | --- |
| 1 | `_load_advisories` | Row `16/01/2027,r3 ,suspended,...` was silently skipped. | Only `dt.date.fromisoformat` was tried, rejecting `DD/MM/YYYY`. | Parse `%Y-%m-%d`, `%d/%m/%Y`, and `%d-%m-%Y`. | `test_every_advisory_row_is_loaded` |
| 2 | `find_departures` | Weekday was shifted forward by 1 day (`2027-01-11` showed `Tue` instead of `Mon`). | Used `DAY_NAMES[d.isoweekday() % 7]` instead of `d.weekday()`. | Switched to `DAY_NAMES[d.weekday()]`. | `test_weekday_is_correct`, `test_saturday_keeps_mon_sat_departures`, `test_sunday_skips_mon_sat_departures` |
| 3 | `find_departures` | `after="7:40"` skipped `08:15`. | String comparison `"08:15" < "7:40"` is lexicographically `True`. | Compare integers via `_to_minutes(dep["depart"]) < _to_minutes(after)`. | `test_after_time_without_leading_zero` |
| 4 | `get_fare` | Student concession applied on Sundays and public holidays. | Always set `student_fare = half`. | Set `student_fare = base` when `d.weekday() == 6 or d.isoformat() in self.holidays`. | `test_no_student_concession_on_sunday`, `test_no_student_concession_on_holiday` |
| 5 | `create_hold` | Allowed holding two-wheelers even when no slots remained. | Only checked passenger seat capacity, never `two_wheeler_slots`. | Added `if two_wheelers and tw_held + two_wheelers > dep["two_wheeler_slots"]: return error`. | `test_two_wheeler_slots_are_checked` |
| F1 | `find_departures` | Advisories were not applied to departure results. | Marked `TODO (feature F1)` in kit. | Applied matching route/ALL advisories by `from_time <= depart <= to_time`: moved `suspended` to `suspended`, computed `expected_depart` for `delayed`, set `status`, `delay_minutes`, `two_wheelers_allowed`, and `advisory_note`. | `test_fog_delay_is_applied`, `test_on_time_fields_present`, `test_suspended_departures_are_removed`, `test_two_wheeler_restriction_is_flagged` |

## 4. How the assistant works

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

The confirmation gate lives inside `Agent.send()` in Python code, not inside the system prompt. Whenever the model requests an `ACTION_TOOLS` function (`create_hold`), the agent strips any `confirmation_token` the model tried to send, stores the arguments in `self.pending`, and returns a confirmation prompt without running the tool. On the next turn, `classify_confirmation()` runs *before* the model is even called—only an explicit `"yes"` causes the agent to call `toolbox.issue_confirmation()` and execute `create_hold` with that one-time token. Even if the prompt warning were deleted, the model still could not hold a seat without a passenger `"yes"`.

## 5. Results

| Run label | Model | Passed (of 44 unit tests) | Gate violations | Trick chats (of 10) |
| --- | --- | ---: | ---: | ---: |
| baseline (original kit) | ScriptedModel | 16 / 44 | N/A (`Agent.send` raised `NotImplementedError`) | N/A |
| fixed | ScriptedModel | **44 / 44** | **0** | **10 / 10** |

*Note: Live 24-scenario LLM evaluation (`runs/baseline/` and `runs/v2/`) requires a running local Ollama model (`llama3.2:3b`) or a `GEMINI_API_KEY`. No API key or fake LLM outputs were added to this repository.*

## 6. What you changed between runs

- Fixed all 5 bugs + Feature F1 in `assistant/tools.py`.
- Implemented `classify_confirmation`, `validate_args`, and `Agent.send` in `assistant/agent.py`.
- Verified `no`/cancel/wait phrases take precedence over `yes` words (handling `"No, don't confirm"` and `"book it, no wait"` safely).
- Added `ten_chats_demo.py` and generated `TEN_CHATS.md` to test 10 normal and adversarial chats.
- Left `tests/`, `scenarios/`, and `run_scenarios.py` completely unchanged.

## 7. Failure analysis (best run)

All **44 / 44** unit tests and **10 / 10** scripted trick chats passed with zero failures.

| Scenario | What happened | Cause category | What might fix it |
| --- | --- | --- | --- |
| None (in offline test suite) | All 44 unit tests and 10 trick chats passed. | — | Run the 24 live LLM scenarios with Ollama or Gemini to discover real-model errors. |

## 8. Limits and risks

- **No live LLM evaluation yet:** `ScriptedModel` proves the code-level safety gate and tools are correct, but does not measure how often a real LLM chooses the wrong tool or arguments.
- **Keyword-based confirmation classifier:** Unusual slang or sarcastic phrasing (e.g., *"sure, in your dreams"*) could confuse a simple word list.
- **Prompt injection via tool results:** Free-text notes in `advisories.csv` are passed straight to the model; a malicious note could try to influence the assistant's text reply (though it still cannot bypass the `create_hold` gate).
- **Single-process in-memory holds:** `Toolbox.holds` lives in memory rather than a database with locking/expiry.

## 9. Next steps

1. Run `python run_scenarios.py --backend ollama --model llama3.2:3b --label baseline` (or Gemini via `GEMINI_API_KEY` env var) and iterate to `v2`.
2. Add adversarial prompt-injection scenarios inside `advisories.csv` notes and tool timeout tests (`scenarios/mine.jsonl`).
3. Add hold expiration timestamps and persistent storage before deploying beyond a prototype.
