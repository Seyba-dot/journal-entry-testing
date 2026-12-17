"""
Journal entry testing
=====================
Runs the standard audit tests on a general ledger export and lists the journals
worth a closer look. Auditors must test journals for management override of
controls (ISA 240); these are the usual first filters.

Each test is a question, not a verdict. A flagged journal is not wrong; it is a
journal someone should be able to explain.

Run:  python je_tests.py data/journals.csv
Only uses the Python standard library.
"""

import csv
import math
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal

# ---- Settings an audit team would agree at planning ----
YEAR_END = date(2026, 12, 31)
APPROVAL_LIMIT = Decimal("10000")          # journals at or above this need a second approver
JUST_BELOW = Decimal("0.95")               # flag 95% to 99.99% of the limit
ROUND_MIN = Decimal("5000")                # round amounts only matter above this size
WORK_HOURS = (7, 20)                       # postings outside 07:00 to 20:00 are flagged
BANK_HOLIDAYS = {date(2026, 1, 1), date(2026, 4, 3), date(2026, 4, 6), date(2026, 5, 4),
                 date(2026, 5, 25), date(2026, 8, 31), date(2026, 12, 25), date(2026, 12, 28)}


def load(path):
    """Read journal lines and group them into journals."""
    journals = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["date"] = date.fromisoformat(r["date"])
            r["posted_at"] = datetime.fromisoformat(r["posted_at"])
            r["debit"] = Decimal(r["debit"] or "0")
            r["credit"] = Decimal(r["credit"] or "0")
            journals[r["journal_id"]].append(r)
    return journals


def size(lines):
    """A journal's size = its total debits."""
    return sum(l["debit"] for l in lines)


# ------------------------------- the tests -------------------------------
def unbalanced(j, lines):
    d, c = sum(l["debit"] for l in lines), sum(l["credit"] for l in lines)
    return f"Debits {d:,.2f} do not equal credits {c:,.2f}" if d != c else None


def weekend_or_holiday(j, lines):
    p = lines[0]["posted_at"].date()
    if p.weekday() >= 5:
        return f"Posted on a {p.strftime('%A')}"
    if p in BANK_HOLIDAYS:
        return "Posted on a bank holiday"


def out_of_hours(j, lines):
    h = lines[0]["posted_at"].hour
    if not WORK_HOURS[0] <= h < WORK_HOURS[1]:
        return f"Posted at {lines[0]['posted_at'].strftime('%H:%M')}"


def round_amount(j, lines):
    s = size(lines)
    if s >= ROUND_MIN and s % 1000 == 0:
        return f"Round amount of {s:,.0f}: estimates and made-up entries are often round"


def just_below_limit(j, lines):
    s = size(lines)
    if APPROVAL_LIMIT * JUST_BELOW <= s < APPROVAL_LIMIT:
        return f"{s:,.2f} is just under the {APPROVAL_LIMIT:,.0f} approval limit"


def self_approved(j, lines):
    l = lines[0]
    if size(lines) >= APPROVAL_LIMIT and (not l["approved_by"] or l["approved_by"] == l["prepared_by"]):
        return f"Over the approval limit but approved by {l['approved_by'] or 'nobody'} (prepared by {l['prepared_by']})"


def after_year_end(j, lines):
    l = lines[0]
    if l["date"] <= YEAR_END < l["posted_at"].date():
        return f"Dated {l['date']} but posted {l['posted_at'].date()}, after the year end"


TESTS = [unbalanced, weekend_or_holiday, out_of_hours, round_amount,
         just_below_limit, self_approved, after_year_end]


def duplicates(journals):
    """Journals with the same date, amount and description as another journal."""
    seen, flags = {}, {}
    for j, lines in sorted(journals.items()):
        key = (lines[0]["date"], size(lines), lines[0]["description"].lower())
        if key in seen:
            flags[j] = f"Same date, amount and description as {seen[key]}"
        else:
            seen[key] = j
    return flags


def benford(journals):
    """Compare first digits of all line amounts with Benford's law.
    Natural financial data starts with 1 about 30% of the time and 9 about 5%.
    Made-up numbers usually do not. MAD = mean absolute deviation between the
    actual and expected shares. Nigrini's (2012) first digit bands: up to 0.006
    close, 0.006 to 0.012 acceptable, 0.012 to 0.015 marginal, above 0.015
    nonconformity. They are rules of thumb, not a formal test."""
    digits = Counter()
    for lines in journals.values():
        for l in lines:
            amt = l["debit"] or l["credit"]
            if amt >= 10:
                digits[str(amt).lstrip("0.")[0]] += 1
    n = sum(digits.values())
    rows, mad = [], 0.0
    for d in range(1, 10):
        expected = math.log10(1 + 1 / d)
        actual = digits[str(d)] / n
        mad += abs(actual - expected) / 9
        rows.append((d, expected, actual))
    return rows, mad, n


def run(path, out_path="flagged_journals.csv"):
    journals = load(path)
    flags = defaultdict(list)
    for j, lines in journals.items():
        for test in TESTS:
            why = test(j, lines)
            if why:
                flags[j].append((test.__name__, why))
    for j, why in duplicates(journals).items():
        flags[j].append(("duplicate", why))

    counts = Counter(name for f in flags.values() for name, _ in f)
    print("JOURNAL ENTRY TESTING")
    print("=" * 64)
    print(f"Journals tested: {len(journals)}    Lines: {sum(len(v) for v in journals.values())}")
    print(f"Journals flagged: {len(flags)} ({len(flags) / len(journals):.1%})\n")
    for name in [t.__name__ for t in TESTS] + ["duplicate"]:
        print(f"  {name.replace('_', ' '):<22} {counts.get(name, 0):>4}")

    rows, mad, n = benford(journals)
    print(f"\nBENFORD FIRST DIGIT TEST ({n} amounts)")
    print("  digit  expected  actual")
    for d, e, a in rows:
        print(f"    {d}     {e:6.1%}   {a:6.1%}")
    verdict = ("close conformity" if mad <= 0.006 else "acceptable conformity" if mad <= 0.012
               else "marginal conformity" if mad <= 0.015 else "nonconformity: worth a closer look")
    print(f"  MAD = {mad:.4f}: {verdict}")

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["journal_id", "date", "posted_at", "amount", "prepared_by", "description", "tests_failed", "why"])
        for j in sorted(flags, key=lambda k: -len(flags[k])):
            l = journals[j][0]
            w.writerow([j, l["date"], l["posted_at"], size(journals[j]), l["prepared_by"], l["description"],
                        len(flags[j]), " | ".join(why for _, why in flags[j])])
    print(f"\nSaved {len(flags)} flagged journals to {out_path}, most tests failed first")
    return journals, flags, mad


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Run: python je_tests.py data/journals.csv")
    run(sys.argv[1])
