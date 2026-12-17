"""Checks that every problem planted in the sample data is caught.
Run: python -m unittest test_je_tests.py
"""
import os
import tempfile
import unittest

import je_tests

HERE = os.path.dirname(os.path.abspath(__file__))


class PlantedProblems(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = os.path.join(tempfile.mkdtemp(), "flagged.csv")
        cls.journals, cls.flags, cls.mad = je_tests.run(os.path.join(HERE, "data", "journals.csv"), out)
        cls.by_desc = {}
        for j, f in cls.flags.items():
            cls.by_desc.setdefault(cls.journals[j][0]["description"], set()).update(name for name, _ in f)

    def caught(self, description, test_name):
        self.assertIn(test_name, self.by_desc.get(description, set()), description)

    def test_weekend(self):
        self.caught("Consultancy fee", "weekend_or_holiday")

    def test_bank_holiday(self):
        self.caught("Stock adjustment", "weekend_or_holiday")

    def test_out_of_hours(self):
        self.caught("Reclass expenses", "out_of_hours")

    def test_round_amount(self):
        self.caught("Bonus provision", "round_amount")

    def test_just_below_limit(self):
        self.caught("Marketing invoice", "just_below_limit")

    def test_self_approved(self):
        self.caught("Equipment purchase", "self_approved")

    def test_after_year_end(self):
        self.caught("Year end revenue adjustment", "after_year_end")

    def test_unbalanced(self):
        self.caught("Accrual correction", "unbalanced")

    def test_duplicate(self):
        self.caught("Supplier invoice 4471", "duplicate")

    def test_not_too_noisy(self):
        # A test that flags everything is useless: keep it under 5% of journals
        self.assertLess(len(self.flags) / len(self.journals), 0.05)

    def test_benford_conforms_on_clean_data(self):
        self.assertLess(self.mad, 0.012)


if __name__ == "__main__":
    unittest.main()
