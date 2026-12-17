# Journal entry testing

A Python tool that runs the standard audit tests on a year of journals and lists the ones someone should be able to explain.

All data is made up, built by `make_sample_data.py` for a fictional company, with nine problems planted on purpose.

## The audit problem it addresses

Auditors must respond to the risk that management overrides controls (ISA 240), and testing journal entries is the standard response. A company posts hundreds or thousands of journals a year. Nobody can read them all, so the auditor filters for the ones that look unusual. This tool runs those filters in one go.

## The tests

| Test | Why an auditor cares |
|---|---|
| Debits do not equal credits | The books should never accept this. If they do, something is broken |
| Posted at a weekend or on a bank holiday | Few legitimate reasons to post when the office is closed |
| Posted out of hours (before 07:00 or after 20:00) | As above |
| Round amount (multiple of 1,000, at least 5,000) | Estimates and invented entries tend to be round |
| Just under the approval limit (95% to 99.99%) | Can mean someone is avoiding a second approver |
| Over the limit but self approved, or not approved | Segregation of duties failed |
| Dated before the year end, posted after | Year end figures changed after the close: cut off risk |
| Duplicate (same date, amount and description) | Entered twice by mistake, or on purpose |
| **Benford's law** on all amounts | In natural data about 30% of amounts start with 1 and under 5% with 9. Invented numbers rarely follow this pattern |

The settings (year end, approval limit, working hours, bank holidays) sit at the top of `je_tests.py`, as an audit team would agree them at planning.

## Example output (sample data)

```
Journals tested: 653    Lines: 1306
Journals flagged: 12 (1.8%)

  unbalanced                1
  weekend or holiday        2
  out of hours              1
  round amount              1
  just below limit          4
  self approved             1
  after year end            1
  duplicate                 1

BENFORD FIRST DIGIT TEST: MAD = 0.0099, acceptable conformity
```

All nine planted problems are caught. Three ordinary journals also land just under the approval limit. That is realistic: a flag is a question, and most have an innocent answer.

## Run it

Plain Python 3, no installs needed.

```bash
python make_sample_data.py          # rebuild the sample data (optional)
python je_tests.py data/journals.csv
python -m unittest test_je_tests.py
```

Flagged journals are saved to `flagged_journals.csv`, sorted with the journals that failed the most tests first.

## Value in an audit

- **Risk addressed:** management override of controls, cut off, and segregation of duties.
- **Time saved:** 653 journals cut to 12 for a person to look at.
- **Quality:** the same tests run the same way every time, and eleven automated checks confirm that each planted problem is found and that the tool does not flag more than 5% of journals.

## Limits

- The thresholds are judgement calls. Change them for each client.
- Benford's law fits large sets of natural amounts. It does not fit fixed prices, small samples or amounts with a cap.
- The Benford bands (close up to 0.006, acceptable to 0.012, marginal to 0.015) are Nigrini's (2012) rules of thumb, not a formal statistical test.
