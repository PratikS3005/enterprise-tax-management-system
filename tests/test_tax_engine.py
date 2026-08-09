"""
Unit Test Suite for Enterprise Tax Management Engine
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import unittest
from src.core.tax_engine import TaxEngine
from src.core.form16_parser import Form16Parser

class TestTaxEngine(unittest.TestCase):
    def setUp(self):
        self.engine = TaxEngine()
        self.parser = Form16Parser()

    def test_hra_exemption_calculation(self):
        basic = 600000.0
        actual_hra = 240000.0
        rent_paid = 240000.0 # Rent - 10% basic = 240k - 60k = 180k; 50% basic = 300k
        exemption = self.engine.calculate_hra_exemption(basic, actual_hra, rent_paid, is_metro=True)
        self.assertEqual(exemption, 180000.0)

    def test_old_regime_tax_rebate_87a(self):
        # Gross 5.5L - 50k std ded = 5L taxable (gets full 87A rebate)
        res = self.engine.calculate_old_regime_tax(gross_salary=550000.0)
        self.assertEqual(res["taxable_income"], 500000.0)
        self.assertEqual(res["total_tax_liability"], 0.0)

    def test_new_regime_tax_rebate_87a(self):
        # Gross 7.75L - 75k std ded = 7L taxable (gets full 87A rebate in new regime)
        res = self.engine.calculate_new_regime_tax(gross_salary=775000.0)
        self.assertEqual(res["taxable_income"], 700000.0)
        self.assertEqual(res["total_tax_liability"], 0.0)

    def test_regime_comparison(self):
        # High salary with deductions: Gross 15L, Basic 7L, HRA 2L, Rent 2.5L, 80C 1.5L, 80D 25k
        res = self.engine.compare_regimes(
            gross_salary=1500000.0,
            basic_salary=700000.0,
            actual_hra=200000.0,
            rent_paid=250000.0,
            sec_80c=150000.0,
            sec_80d=25000.0
        )
        self.assertIn("recommended_regime", res)
        self.assertGreaterEqual(res["tax_savings"], 0.0)

    def test_form16_pan_validation(self):
        self.assertTrue(self.parser.validate_pan("ABCDE1234F"))
        self.assertFalse(self.parser.validate_pan("INVALID123"))

if __name__ == "__main__":
    unittest.main()
