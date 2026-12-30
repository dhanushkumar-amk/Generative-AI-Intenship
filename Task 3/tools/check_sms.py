"""QA checker for app notifications made from SMS templates (Jalrekha River Ferries, fictional).

Usage (from the repository folder):

    python tools/check_sms.py \\
        --source source/sms_templates_en_fixed.csv \\
        --glossary glossary_filled.csv \\
        --notifications notifications.csv \\
        --out qa_report.md

Try it first on the worked example:

    python tools/check_sms.py --source examples/source_example.csv \\
        --glossary examples/glossary_example.csv \\
        --notifications examples/notifications_example.csv --out examples/qa_report_example.md

Hard checks (each one must pass for every template):
  source     the source file is clean: unique ids, known placeholders, balanced braces, no emoji
  coverage   exactly one notification row per source template, ai_raw and final both filled in
  placeholders  the final text has exactly the same {placeholders} as the SMS
  numbers    every number written in the SMS (outside placeholders) appears in the final text
  money      amounts are written with the rupee sign, not with Rs
  keep       glossary terms with the rule keep appear unchanged
  same       terms with the rule same use your target wording (one of the | options)
  plain      difficult terms are gone, and your target wording is there instead
  leave_out  terms with the rule leave_out do not appear
  emoji      no emoji or pictographs
  length     at most 80 characters as you write it, and at most 100 characters
             after every placeholder is filled with its longest sample value

Warnings (reported, not failures): final identical to ai_raw, very large edits.

The checker reads CSV files as UTF-8. Save from Google Sheets or LibreOffice with UTF-8.
Uses only the Python standard library. Exit code 0 means no hard failures.
"""
import argparse
import csv
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

VERSION = "2.0"
ROOT = Path(__file__).resolve().parent.parent

MAX_WRITTEN = 80
MAX_FILLED = 100
PRIORITIES = {"high", "normal", "low"}
RULES = ("keep", "same", "plain", "leave_out")
CATEGORIES = {"delay", "suspension", "restriction", "hold", "pass", "fare", "lost_found", "timetable",
              "safety", "service"}
PH_RE = re.compile(r"\{([a-z_]+)\}")
NUM_RE = re.compile(r"\d+(?:[:.,]\d+)*")


# ----------------------------------------------------------------- helpers
def read_csv(path, required):
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
    except UnicodeDecodeError:
        sys.exit(f"{path} is not UTF-8. Download it again from Google Sheets or LibreOffice as UTF-8 CSV.")
    except FileNotFoundError:
        sys.exit(f"File not found: {path}")
    if rows:
        missing = [c for c in required if c not in rows[0]]
        if missing:
            sys.exit(f"{path} is missing column(s): {', '.join(missing)}")
    return [{k: (v or "") for k, v in r.items() if k is not None} for r in rows]


def is_emoji(ch):
    cp = ord(ch)
    return cp > 0xFFFF or 0x2600 <= cp <= 0x27BF or cp in (0xFE0F, 0x200D, 0x2B50, 0x2B06, 0x2B07)


def brace_problems(text):
    stripped = PH_RE.sub("", text)
    return "{" in stripped or "}" in stripped


def term_variants(term):
    term = term.strip()
    words = term.split(" ")
    last = words[-1]
    forms = {last, last + "s", last + "es", last + "d"}
    if last.endswith("y"):
        forms.add(last[:-1] + "ies")
    return [" ".join(words[:-1] + [f]) for f in forms]


def term_in(term, text):
    for v in term_variants(term):
        if re.search(r"(?<![A-Za-z])" + re.escape(v) + r"(?![A-Za-z])", text, flags=re.IGNORECASE):
            return True
    return False


def levenshtein(a, b):
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# ------------------------------------------------------------------ checks
def lint_source(rows, samples):
    problems = []
    seen = Counter(r["template_id"].strip() for r in rows)
    for tid, n in seen.items():
        if n > 1:
            problems.append(f"{tid}: id used {n} times")
    for r in rows:
        tid, text = r["template_id"].strip(), r["text_en"]
        if not tid:
            problems.append("a row has no template_id")
        if r["category"].strip() not in CATEGORIES:
            problems.append(f"{tid}: unknown category '{r['category']}'")
        if r["priority"].strip() not in PRIORITIES:
            problems.append(f"{tid}: unknown priority '{r['priority']}'")
        for name in PH_RE.findall(text):
            if name not in samples:
                problems.append(f"{tid}: unknown placeholder {{{name}}}")
        if brace_problems(text):
            problems.append(f"{tid}: broken brace")
        if any(is_emoji(c) for c in text):
            problems.append(f"{tid}: emoji in source text")
    return problems


def load_glossary(rows):
    terms, problems = [], []
    seen = {}
    for r in rows:
        raw = r["term"]
        term = raw.strip()
        key = term.lower()
        if raw != term:
            problems.append(f"glossary: '{raw}' has extra spaces")
        if key in seen:
            problems.append(f"glossary: '{term}' appears more than once (rows {seen[key]} and {len(terms) + 2})")
            continue
        seen[key] = len(terms) + 2
        rule = r["rule"].strip()
        target = r.get("target", "").strip()
        if rule not in RULES:
            problems.append(f"glossary: '{term}' has unknown rule '{rule}'")
        if rule in ("same", "plain") and not target:
            problems.append(f"glossary: '{term}' has no target wording")
        applies = {c.strip() for c in r.get("applies_to", "").split(",") if c.strip()}
        options = [term] if rule in ("keep", "leave_out") else [o.strip() for o in target.split("|") if o.strip()]
        terms.append({"term": term, "rule": rule, "applies": applies, "options": options})
    return terms, problems


def check_row(src, tr, terms, samples):
    """Return (problems, warnings, info) for one template."""
    problems, warnings = [], []
    en, final, raw = src["text_en"], tr["final"].strip(), tr["ai_raw"].strip()
    if not raw:
        problems.append("coverage: ai_raw is empty")
    if not final:
        return ["coverage: final is empty"], warnings, {}
    if Counter(PH_RE.findall(en)) != Counter(PH_RE.findall(final)):
        problems.append(f"placeholders: expected {sorted(PH_RE.findall(en))}, found {sorted(PH_RE.findall(final))}")
    if brace_problems(final):
        problems.append("placeholders: broken brace in final")
    en_plain, fin_plain = PH_RE.sub(" ", en), PH_RE.sub(" ", final)
    for num in NUM_RE.findall(en_plain):
        if num not in fin_plain:
            problems.append(f"numbers: '{num}' is missing")
    if re.search(r"\bRs\b", final):
        problems.append("money: write the rupee sign directly before the amount, not Rs")
    if any(is_emoji(c) for c in final):
        problems.append("emoji: remove emoji")
    for t in terms:
        if t["applies"] and src["category"].strip() not in t["applies"]:
            continue
        term, options = t["term"], [o for o in t["options"] if term_in(o, fin_plain) or o.lower() in fin_plain.lower()]
        if t["rule"] == "leave_out":
            if term_in(term, fin_plain):
                problems.append(f"leave_out: '{term}' must not appear")
            continue
        if not term_in(term, en_plain):  # placeholders such as {ghat} are not terms
            continue
        if t["rule"] == "keep":
            if term not in final:
                problems.append(f"keep: '{term}' must appear unchanged")
            continue
        if t["rule"] == "plain" and term_in(term, fin_plain):
            problems.append(f"plain: '{term}' is a difficult word, use your target wording")
        if t["options"] and not options:
            problems.append(f"{t['rule']}: '{term}' should be one of: {' | '.join(t['options'])}")
    filled = PH_RE.sub(lambda m: max(samples.get(m.group(1), ["?"]), key=len), final)
    if len(final) > MAX_WRITTEN:
        problems.append(f"length: {len(final)} characters, the limit is {MAX_WRITTEN}")
    if len(filled) > MAX_FILLED:
        problems.append(f"length: {len(filled)} characters when filled, the limit is {MAX_FILLED}")
    edit = levenshtein(raw, final) / max(len(raw), len(final), 1) if raw else 1.0
    if raw and raw == final:
        warnings.append("final is identical to ai_raw (was it really reviewed?)")
    elif edit > 0.6:
        warnings.append(f"very large edit ({edit:.0%}); consider improving the prompt instead")
    return problems, warnings, {"written": len(final), "filled": len(filled), "edit": edit}


# -------------------------------------------------------------------- main
def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="QA checker for app notifications made from SMS templates")
    ap.add_argument("--source", required=True)
    ap.add_argument("--glossary", required=True)
    ap.add_argument("--notifications", required=True)
    ap.add_argument("--samples", default=str(ROOT / "source" / "placeholder_samples.json"))
    ap.add_argument("--out", default="qa_report.md")
    a = ap.parse_args()

    samples = json.loads(Path(a.samples).read_text(encoding="utf-8"))
    src_rows = read_csv(a.source, ["template_id", "category", "priority", "text_en"])
    gl_rows = read_csv(a.glossary, ["term", "rule", "target"])
    tr_rows = read_csv(a.notifications, ["template_id", "ai_raw", "final"])

    source_problems = lint_source(src_rows, samples)
    terms, glossary_problems = load_glossary(gl_rows)
    src = {}
    for r in src_rows:
        src.setdefault(r["template_id"].strip(), r)
    trans = {}
    coverage = []
    for r in tr_rows:
        tid = r["template_id"].strip()
        if tid in trans:
            coverage.append(f"{tid}: more than one notification row")
        elif tid not in src:
            coverage.append(f"{tid}: not in the source file")
        trans.setdefault(tid, r)
    for tid in src:
        if tid not in trans:
            coverage.append(f"{tid}: no notification row")

    results, fail_counter = [], Counter()
    for tid, s in src.items():
        if tid not in trans:
            results.append((tid, s, ["coverage: no notification row"], [], {}))
            fail_counter["coverage"] += 1
            continue
        probs, warns, info = check_row(s, trans[tid], terms, samples)
        for p in probs:
            fail_counter[p.split(":")[0]] += 1
        results.append((tid, s, probs, warns, info))

    passed = sum(1 for r in results if not r[2])
    hard = len(source_problems) + len(glossary_problems) + len(coverage) + sum(len(r[2]) for r in results)
    edits = [r[4]["edit"] for r in results if r[4]]
    untouched = sum(1 for r in results if any("identical" in w for w in r[3]))
    lines = [
        "# Notification QA report", "",
        f"- Checker version: {VERSION}",
        f"- Run at: {dt.datetime.now().isoformat(timespec='seconds')}",
        f"- Source: `{a.source}` ({len(src)} templates)",
        f"- Glossary: `{a.glossary}` ({len(terms)} terms)",
        f"- Notifications: `{a.notifications}` ({len(tr_rows)} rows)", "",
        "## Summary", "",
        "| Measure | Value |", "| --- | --- |",
        f"| Templates that pass every check | {passed} of {len(src)} |",
        f"| Hard problems in total | {hard} |",
        f"| Source file problems | {len(source_problems)} |",
        f"| Glossary problems | {len(glossary_problems)} |",
        f"| Coverage problems | {len(coverage)} |",
        f"| Mean edit rate, ai_raw to final | {(sum(edits) / len(edits)) if edits else 0:.1%} |",
        f"| Rows where final = ai_raw | {untouched} |",
        f"| RESULT | {'PASS' if hard == 0 else 'FAIL'} |", "",
    ]
    for title, items in (("Source file problems", source_problems), ("Glossary problems", glossary_problems),
                         ("Coverage problems", coverage)):
        if items:
            lines += [f"## {title}", ""] + [f"- {x}" for x in items] + [""]
    if fail_counter:
        lines += ["## Failures by check", "", "| Check | Count |", "| --- | --- |"]
        lines += [f"| {k} | {v} |" for k, v in fail_counter.most_common()] + [""]
    lines += ["## Per template", "",
              "| Template | Priority | Characters | When filled | Edit rate | Status | Problems and warnings |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for tid, s, probs, warns, info in results:
        notes = "; ".join(probs + [f"warning: {w}" for w in warns]).replace("|", "/")
        lines.append(f"| {tid} | {s['priority']} | {info.get('written', '')} | {info.get('filled', '')} | "
                     f"{(format(info['edit'], '.0%')) if info else ''} | {'pass' if not probs else 'FAIL'} | {notes} |")
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{passed} of {len(src)} templates pass. Hard problems: {hard}. Report written to {a.out}")
    for x in source_problems + glossary_problems + coverage:
        print("  -", x)
    sys.exit(0 if hard == 0 else 1)


if __name__ == "__main__":
    main()
