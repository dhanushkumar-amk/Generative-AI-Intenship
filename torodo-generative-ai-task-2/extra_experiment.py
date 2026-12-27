"""Extra experiment for Task 2: effect of n-gram order (n = 2, 3, 4, 5) on perplexity,
diversity, copying, and hallucination rate.

Usage:
    python extra_experiment.py

Writes:
    results/extra/order_experiment.csv
    results/extra/samples_n<n>.txt
"""
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from tinygen.fact_check import check_announcement, load_facts  # noqa: E402
from tinygen.metrics import copy_rate, distinct_n  # noqa: E402
from tinygen.ngram import NGramModel, clean_corpus, generate, normalise_line  # noqa: E402

SEED = 2027
N_SAMPLES = 200
K = 0.01


def read_lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def main():
    out = ROOT / "results" / "extra"
    out.mkdir(parents=True, exist_ok=True)

    train = clean_corpus(read_lines(ROOT / "data" / "announcements_train.txt"))
    heldout = [normalise_line(x) for x in read_lines(ROOT / "data" / "announcements_heldout.txt") if x.strip()]
    facts = load_facts(ROOT / "data" / "timetable_facts.csv")
    train_set = set(train)

    with open(out / "order_experiment.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "n", "k", "heldout_perplexity", "distinct_2", "copy_rate",
            "valid", "impossible", "no_claim", "hallucination_rate",
        ])
        for n in (2, 3, 4, 5):
            model = NGramModel(n=n, k=K).fit(train)
            ppl = model.perplexity(heldout)
            rng = random.Random(SEED)
            lines = [generate(model, rng, strategy="sample", temperature=1.0) for _ in range(N_SAMPLES)]
            (out / f"samples_n{n}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            verdicts = [check_announcement(x, facts) for x in lines]
            v, i, nc = (verdicts.count(c) for c in ("valid", "impossible", "no_claim"))
            hall = i / (v + i) if (v + i) else 0.0
            d2 = distinct_n(lines, 2)
            cr = copy_rate(lines, train_set)
            w.writerow([n, K, round(ppl, 3), round(d2, 4), round(cr, 4), v, i, nc, round(hall, 4)])
            print(
                f"n={n} k={K}  ppl={ppl:.3f}  distinct-2={d2:.3f}  copy={cr:.3f}  "
                f"valid={v}  impossible={i}  no_claim={nc}  hallucination={hall:.3f}"
            )
    print("Done. See the results/extra/ folder.")


if __name__ == "__main__":
    main()
