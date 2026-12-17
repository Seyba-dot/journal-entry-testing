"""Builds data/journals.csv: a made-up year of journals for a fictional company,
with nine problems planted on purpose so the tests have something to find.
Run: python make_sample_data.py
"""
import csv
import random
from datetime import date, datetime, timedelta

random.seed(2026)
USERS = ["a.khan", "b.lewis", "c.moreau", "d.silva"]
PAIRS = [("6100 Rent", "2100 Accruals", "Rent accrual"),
         ("6200 Utilities", "1200 Bank", "Utilities paid"),
         ("5000 Cost of sales", "2000 Trade payables", "Supplier invoice"),
         ("1100 Trade receivables", "4000 Revenue", "Sales invoice"),
         ("6300 Repairs", "1200 Bank", "Repairs paid"),
         ("7000 Depreciation", "1510 Accumulated depreciation", "Monthly depreciation"),
         ("6400 Wages", "1200 Bank", "Payroll"),
         ("1200 Bank", "1100 Trade receivables", "Customer receipt")]
HOLIDAYS = {date(2026, 1, 1), date(2026, 4, 3), date(2026, 4, 6), date(2026, 5, 4),
            date(2026, 5, 25), date(2026, 8, 31), date(2026, 12, 25), date(2026, 12, 28)}

rows, n = [], 0


def journal(d, posted, amount, desc, dr, cr, prep, appr, credit=None):
    global n
    n += 1
    jid = f"J{n:05d}"
    rows.append([jid, 1, d.isoformat(), posted.isoformat(timespec="minutes"), dr, desc, f"{amount:.2f}", "", prep, appr])
    rows.append([jid, 2, d.isoformat(), posted.isoformat(timespec="minutes"), cr, desc, "", f"{(credit or amount):.2f}", prep, appr])
    return jid


d = date(2026, 1, 1)
while d <= date(2026, 12, 31):
    if d.weekday() < 5 and d not in HOLIDAYS:
        for _ in range(random.randint(1, 4)):
            dr, cr, desc = random.choice(PAIRS)
            amt = round(random.lognormvariate(6.8, 1.4), 2)
            prep = random.choice(USERS)
            appr = random.choice([u for u in USERS if u != prep]) if amt >= 10000 else ""
            posted = datetime(d.year, d.month, d.day, random.randint(8, 17), random.randint(0, 59))
            journal(d, posted, amt, desc, dr, cr, prep, appr)
    d += timedelta(days=1)

# ---- planted problems ----
journal(date(2026, 3, 14), datetime(2026, 3, 14, 11, 5), 4380.20, "Consultancy fee", "6500 Professional fees", "1200 Bank", "b.lewis", "")       # Saturday
journal(date(2026, 12, 25), datetime(2026, 12, 25, 10, 0), 2210.00, "Stock adjustment", "5000 Cost of sales", "1300 Inventory", "c.moreau", "")  # Christmas Day
journal(date(2026, 6, 9), datetime(2026, 6, 9, 23, 41), 3120.55, "Reclass expenses", "6300 Repairs", "6200 Utilities", "d.silva", "")            # 23:41
journal(date(2026, 9, 30), datetime(2026, 9, 30, 14, 2), 25000.00, "Bonus provision", "6400 Wages", "2100 Accruals", "a.khan", "b.lewis")      # round
journal(date(2026, 10, 15), datetime(2026, 10, 15, 9, 30), 9850.00, "Marketing invoice", "6600 Marketing", "2000 Trade payables", "c.moreau", "")  # just below limit
journal(date(2026, 11, 3), datetime(2026, 11, 3, 15, 12), 15340.75, "Equipment purchase", "1500 Equipment", "1200 Bank", "d.silva", "d.silva")  # self approved
journal(date(2026, 12, 31), datetime(2027, 1, 8, 10, 20), 7420.10, "Year end revenue adjustment", "1100 Trade receivables", "4000 Revenue", "a.khan", "")  # after year end
journal(date(2026, 7, 21), datetime(2026, 7, 21, 13, 0), 1875.40, "Accrual correction", "6100 Rent", "2100 Accruals", "b.lewis", "", credit=1785.40)  # unbalanced
dup = (date(2026, 5, 12), datetime(2026, 5, 12, 10, 0), 2640.00, "Supplier invoice 4471", "5000 Cost of sales", "2000 Trade payables", "c.moreau", "")
journal(*dup)
journal(dup[0], datetime(2026, 5, 12, 16, 45), *dup[2:])  # entered twice

with open("data/journals.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["journal_id", "line", "date", "posted_at", "account", "description", "debit", "credit", "prepared_by", "approved_by"])
    w.writerows(rows)
print(f"Wrote {n} journals, {len(rows)} lines")
