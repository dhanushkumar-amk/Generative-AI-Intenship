# Findings: tiny announcement generator

Task 2: N-Gram Text Generator and Evaluation — Jalrekha River Ferries (fictional)

## 1. Bug log

One row per bug fixed in `tinygen/` (the six bugs that gave wrong answers, plus the TODOs completed to pass all 25 tests).

| # | File and function | What was wrong | How you found it (test name) | Your fix |
| --- | --- | --- | --- | --- |
| 1 | `tinygen/ngram.py` — `clean_corpus` | Deduplicated on raw lines (`if raw in seen`) *before* calling `normalise_line(raw)`, dropping cut-off/case-variant duplicates in the wrong order. | `test_clean_rules`, `test_clean_corpus_size` | Normalise first, drop empty lines and lines not ending in `.`, `!`, or `?`, then check `if line in seen`. |
| 2 | `tinygen/ngram.py` — `tokenize` | Used `line.split()` instead of `TOKEN_RE`, so punctuation stayed glued to words (e.g. `"1."`). | `test_tokenize` | Changed to `return TOKEN_RE.findall(line)`. |
| 3 | `tinygen/ngram.py` — `NGramModel.prob` | Add-k smoothing denominator used `context_totals[ctx] + k` instead of `context_totals[ctx] + k * V`, so probabilities summed to more than 1. | `test_probabilities_sum_to_one` | Multiplied `k` by `len(self.vocab)` in the denominator. |
| 4 | `tinygen/ngram.py` — `NGramModel.perplexity` | Used base-10 log (`math.log10`) instead of natural log (`math.log`) inside `math.exp(...)`. | `test_perplexity_uses_natural_log` | Changed `math.log10` to `math.log`. |
| 5 | `tinygen/ngram.py` — `apply_temperature` | Divided probabilities by `temperature` (`p / temperature`) instead of raising them to `1 / temperature` (`p ** (1 / temperature)`), so temperature had no effect after renormalising. | `test_temperature` | Changed to `p ** (1.0 / temperature)` before renormalising. |
| 6 | `tinygen/ngram.py` — `top_p_filter` | Checked `if cum + prob >= p: break` *before* adding the token, which excluded the token that actually reaches `p` (returning `{}` when the first token exceeded `p`). | `test_top_p_keeps_the_token_that_reaches_p` | Added the token and updated `cum` first, then checked `if cum >= p: break`. |
| TODO | `tinygen/ngram.py` — `normalise_time` & `normalise_line` | `normalise_time` raised `NotImplementedError`; `normalise_line` skipped rule 2 (HTML tags) and rule 4 (times). | `test_times`, `test_entities_tags_and_spaces`, `test_full_line_with_time` | Implemented 24-hour HH:MM regex conversion in `normalise_time`, stripped tags with `re.sub(r"<[^>]+>", " ", line)`, and called `normalise_time(line)`. |
| TODO | `tinygen/ngram.py` — `top_k_filter` | Raised `NotImplementedError`. | `test_top_k` | Sorted by `(-prob, word)`, kept top `k`, and renormalised. |
| TODO | `tinygen/metrics.py` — `distinct_n`, `copy_rate` | Both raised `NotImplementedError`. | `test_distinct_2`, `test_distinct_n_does_not_join_lines`, `test_copy_rate` | Implemented per-line n-gram uniqueness ratio and exact-match copy rate. |
| TODO | `tinygen/fact_check.py` — `parse_announcement`, `check_announcement` | Both raised `NotImplementedError`. | `test_parse`, `test_valid`, `test_hinglish_valid`, `test_wrong_destination_is_impossible`, `test_wrong_jetty_or_vessel_is_impossible`, `test_no_claim`, `test_training_data_never_impossible` | Extracted first match for time, destination, jetty, and vessel, and checked claims against `timetable_facts.csv`. |

## 2. Cleaning

Numbers from `results/clean_stats.json`:

| Raw lines | Removed: empty | Removed: cut off | Removed: duplicates | Clean lines |
| --- | --- | --- | --- | --- |
| 3200 | 26 | 54 | 2062 | 1058 |

## 3. Perplexity on the held-out lines

Numbers from `results/perplexity.csv` (`vocab_size = 275` for all rows):

| n | k | Perplexity |
| --- | --- | --- |
| 2 | 1.0 | 12.694 |
| 2 | 0.1 | 6.732 |
| 2 | 0.01 | 5.164 |
| 3 | 1.0 | 17.34 |
| 3 | 0.1 | 6.154 |
| 3 | 0.01 | 3.535 |

## 4. Generation (trigram, k = 0.01, 200 lines per setting)

Numbers from `results/generation_metrics.csv`:

| setting | samples | distinct_2 | copy_rate | valid | impossible | no_claim | hallucination_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| greedy | 200 | 0.005 | 0.0 | 200 | 0 | 0 | 0.0 |
| sample_t1.0 | 200 | 0.7227 | 0.01 | 18 | 38 | 144 | 0.6786 |
| sample_t0.5 | 200 | 0.1028 | 0.04 | 44 | 92 | 64 | 0.6765 |
| sample_t1.5 | 200 | 0.9393 | 0.0 | 3 | 5 | 192 | 0.625 |
| top_k5 | 200 | 0.0699 | 0.03 | 36 | 70 | 94 | 0.6604 |
| top_p0.9 | 200 | 0.5705 | 0.015 | 27 | 54 | 119 | 0.6667 |

Sample lines from `results/samples/`:

- **greedy**
  - valid: `the 18:30 ferry to rajhans ghat is delayed by 25 minutes due to heavy traffic on the river.`
  - impossible: *(none — all 200 lines are identical)*
- **sample_t1.0**
  - valid: `the 18:30 ferry to rajhans ghat jaane wali 15:00 an 19:40 fog glasses 15:20 17:00 16:05 rope 09:40 15:20 08:45 board off 10:50 40 fog 17:40 sold cover 10:10 08:40 was 15:10 08:10 13:10 20:15 due it 11:00 green jaane`
  - impossible: `the 18:30 ferry to ranibagan ghat is delayed by 15 minutes due to heavy traffic on the river.`
- **sample_t0.5**
  - valid: `the 07:05 ferry to rajhans ghat is delayed by 25 minutes due to a late arrival.`
  - impossible: `the 11:00 ferry to phulpara ghat.`
- **sample_t1.5**
  - valid: `passengers for rajhans ghat for box 16:05 passengers shawl kokil delayed heavy doyel wear the yellow coming check school 25 luggage traffic heavy black 11:15 09:10, 15:10 departure 14:00 shed 5 17:00 today 13:50 shimulbari will 16:05 luggage was`
  - impossible: `passengers for rajhans ghat will leave from passengers a 15:10 15:20 30 13:00 10:40 09:45 06:00 17:00 notebook smoking mv 17:30 12:15 collect 20 of monthly 3 late 12:30 ridden 10:50 08:10 12:15 19:30 10:00 kanakchampa glasses 30 07:10 18:30`
- **top_k5**
  - valid: `the 18:00 ferry to kalachar ghat is delayed by 10 minutes due to fog.`
  - impossible: `the 09:00 ferry to rajhans ghat, please board mv machranga. please collect it from the ticket counter at rajhans ghat is delayed by 15 minutes due to an engine check.`
- **top_p0.9**
  - valid: `the 10:00 ferry to kalachar ghat is delayed by 15 minutes due to low water.`
  - impossible: `a white pair of glasses was found on mv bulbuli. please collect it from the ticket counter at shimulbari ghat jaane wali 07:05 16:30 06:40 16:05 emergency black 08:40 06:20 due dhyan 17:30 06:00 06:30 emergency engine blue before`

## 5. Questions

**Q1.** Which n and k gave the lowest held-out perplexity? Why is k = 1 so much worse than k = 0.01 for this corpus? (Hint: look at the vocabulary size.)

The lowest held-out perplexity in `results/perplexity.csv` was **3.535**, achieved by `n = 3, k = 0.01`. With `vocab_size = 275`, add-k smoothing adds `k * V` to every denominator: when `k = 1.0`, it adds `275` pseudo-counts to every context, which swamps the real counts of this small 1,058-line corpus and wastes probability mass on unseen tokens. With `k = 0.01`, it only adds `2.75` pseudo-counts, so the model trusts the actual training patterns much more strongly while still assigning non-zero probability to unseen events.

**Q2.** Greedy decoding gave the same line 200 times. Why does that happen? Is that line copied from the training data? How do you know?

Greedy decoding is completely deterministic: it always chooses `min(dist, key=lambda w: (-dist[w], w))`, ignoring the random number generator. Starting from the same empty history, it takes the exact same path every time, producing `the 18:30 ferry to rajhans ghat is delayed by 25 minutes due to heavy traffic on the river.` 200 times (`distinct_2 = 0.005`). That line is **not** copied from the training data: `copy_rate` in `results/generation_metrics.csv` is `0.0`, and checking it directly against the cleaned training set returns `False`.

**Q3.** Compare the hallucination rate for temperature 0.5, 1.0 and 1.5. Did a lower temperature make the generator more truthful? Use your numbers.

No — lowering the temperature did **not** make the generator more truthful. At `temperature = 0.5`, the hallucination rate was **0.6765** (44 valid, 92 impossible), almost identical to `temperature = 1.0` at **0.6786** (18 valid, 38 impossible). At `temperature = 1.5`, the hallucination rate was slightly lower at **0.625**, but only because almost every line became incoherent word salad with no parseable claim (`no_claim = 192`, leaving only 3 valid and 5 impossible lines). Lower temperature made the text more repetitive and fluent (`distinct_2` dropped from `0.7227` to `0.1028`), which actually produced *more* impossible timetable claims in absolute terms (92 vs 38).

**Q4.** Pick one line from your samples that the fact checker marked "impossible". Explain, token by token, how a model that only sees the previous two tokens produced it.

From `sample_t1.0`:
> `the 18:30 ferry to ranibagan ghat is delayed by 15 minutes due to heavy traffic on the river.`

- `("<s>", "<s>") -> "the"`: common announcement opening.
- `("<s>", "the") -> "18:30"`: common departure time following `"the"`.
- `("the", "18:30") -> "ferry"`: `"ferry"` regularly follows a time.
- `("18:30", "ferry") -> "to"`: `"to"` connects `"ferry"` to a destination.
- `("ferry", "to") -> "ranibagan"`: **the error happens here.** The time `"18:30"` has fallen out of the two-token context window, so the model only sees `("ferry", "to")`. It picks `"ranibagan"` because it is a common destination overall, even though there is no `18:30` ferry to Ranibagan Ghat in `timetable_facts.csv`.
- Every remaining token (`"ghat"`, `"is"`, `"delayed"`, `"by"`, `"15"`, `"minutes"`, `"due"`, `"to"`, `"heavy"`, `"traffic"`, `"on"`, `"the"`, `"river"`, `"."`) follows the two tokens right before it smoothly, producing a natural-sounding but false announcement.

**Q5.** Describe your extra experiment (see the README). What did you change, what were the hallucination rate and copy rate, and what trade-off do you see?

In `extra_experiment.py` (saved to `results/extra/order_experiment.csv`), I varied the n-gram order `n` from 2 to 5 while keeping `k = 0.01`, `strategy = "sample"`, `temperature = 1.0`, `SEED = 2027`, and `N_SAMPLES = 200`:

| n | k | heldout_perplexity | distinct_2 | copy_rate | valid | impossible | no_claim | hallucination_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 0.01 | 5.164 | 0.178 | 0.000 | 11 | 53 | 136 | 0.828 |
| 3 | 0.01 | 3.535 | 0.723 | 0.010 | 18 | 38 | 144 | 0.679 |
| 4 | 0.01 | 3.266 | 0.841 | 0.015 | 28 | 36 | 136 | 0.562 |
| 5 | 0.01 | 3.313 | 0.873 | 0.010 | 27 | 19 | 154 | 0.413 |

Increasing `n` from 2 to 5 cut the hallucination rate in half (from **0.828** to **0.413**), because longer contexts let the model keep the departure time and destination linked more often. However, held-out perplexity bottoms out at `n = 4` (**3.266**) and starts rising again at `n = 5` (**3.313**) due to data sparsity, and even at `n = 5` the copy rate stays low (**0.010**) while more than 40% of factual claims are still impossible. There is a clear bias-variance trade-off: larger `n` captures longer-range rules but sees rarer contexts on a small corpus.

**Q6.** In 4 to 6 sentences: what does this tiny model teach you about why large language models can state false facts fluently? What would you check before a generated announcement is read out at a real ferry ghat?

This tiny model shows that fluency and truth are two completely different things. A generator predicts the next plausible token from local word patterns, so it can stitch together a departure time from one route, a destination from another, and a delay reason from a third in perfectly natural grammar. Decoding tricks like lower temperature or top-p make the wording steadier, but they do not give the model any access to a real timetable or database. Large language models operate on a far larger context and parameter scale, yet the same core limitation remains: without grounding in verified data, they can still state false details with complete confidence. Before any generated announcement is read out at a real ferry ghat, I would check its departure time, destination ghat, jetty number, vessel name, and delay status automatically against the live timetable and have an operations staff member approve it.
