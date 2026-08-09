"""
Enterprise Income Tax Computation Engine
Supports Indian Tax Code (FY 2024-25 / AY 2025-26 rules)
Comparative Analysis for Old vs. New Tax Regimes.
"""

class TaxEngine:
    def __init__(self):
        pass

    @staticmethod
    def calculate_hra_exemption(basic_salary, actual_hra, rent_paid, is_metro=True):
        """Calculates Section 10(13A) HRA Exemption."""
        if actual_hra <= 0 or rent_paid <= 0:
            return 0.0
        
        opt1 = actual_hra
        opt2 = max(0.0, rent_paid - (0.10 * basic_salary))
        opt3 = (0.50 if is_metro else 0.40) * basic_salary
        
        return round(min(opt1, opt2, opt3), 2)

    def calculate_old_regime_tax(self, gross_salary, basic_salary=0, actual_hra=0, rent_paid=0, is_metro=True,
                                sec_80c=0, sec_80d=0, sec_80nps=0, sec_80tta=0, other_deductions=0):
        """Calculates Tax under Old Regime."""
        # 1. Exemptions
        hra_exempt = self.calculate_hra_exemption(basic_salary, actual_hra, rent_paid, is_metro)
        std_deduction = 50000.0
        
        net_salary = max(0.0, gross_salary - hra_exempt - std_deduction)

        # 2. Section 80 Chapter VI-A Deductions
        ded_80c = min(150000.0, max(0.0, sec_80c))
        ded_80d = min(75000.0, max(0.0, sec_80d))
        ded_nps = min(50000.0, max(0.0, sec_80nps))
        ded_tta = min(10000.0, max(0.0, sec_80tta))
        total_chapter_6a = ded_80c + ded_80d + ded_nps + ded_tta + max(0.0, other_deductions)

        taxable_income = max(0.0, net_salary - total_chapter_6a)

        # 3. Slab Tax Computation
        tax = 0.0
        if taxable_income > 1000000.0:
            tax += (taxable_income - 1000000.0) * 0.30 + 112500.0
        elif taxable_income > 500000.0:
            tax += (taxable_income - 500000.0) * 0.20 + 12500.0
        elif taxable_income > 250000.0:
            tax += (taxable_income - 250000.0) * 0.05

        # 4. Section 87A Rebate (Taxable income <= 5L)
        rebate = 0.0
        if taxable_income <= 500000.0:
            rebate = min(tax, 12500.0)

        tax_after_rebate = max(0.0, tax - rebate)
        cess = tax_after_rebate * 0.04
        total_tax = tax_after_rebate + cess

        return {
            "regime": "Old Regime",
            "gross_salary": gross_salary,
            "exemptions": round(hra_exempt + std_deduction, 2),
            "total_deductions": round(total_chapter_6a, 2),
            "taxable_income": round(taxable_income, 2),
            "base_tax": round(tax, 2),
            "rebate_87a": round(rebate, 2),
            "cess": round(cess, 2),
            "total_tax_liability": round(total_tax, 2)
        }

    def calculate_new_regime_tax(self, gross_salary):
        """Calculates Tax under New Regime (FY 2024-25 / AY 2025-26 Budget Rules)."""
        std_deduction = 75000.0
        taxable_income = max(0.0, gross_salary - std_deduction)

        # Slabs for FY 24-25: 0-3L: 0%, 3-7L: 5%, 7-10L: 10%, 10-12L: 15%, 12-15L: 20%, >15L: 30%
        tax = 0.0
        if taxable_income > 1500000.0:
            tax += (taxable_income - 1500000.0) * 0.30 + 140000.0
        elif taxable_income > 1200000.0:
            tax += (taxable_income - 1200000.0) * 0.20 + 80000.0
        elif taxable_income > 1000000.0:
            tax += (taxable_income - 1000000.0) * 0.15 + 50000.0
        elif taxable_income > 700000.0:
            tax += (taxable_income - 700000.0) * 0.10 + 20000.0
        elif taxable_income > 300000.0:
            tax += (taxable_income - 300000.0) * 0.05

        # Section 87A Rebate for New Regime (Taxable income <= 7L gets max 25k rebate)
        rebate = 0.0
        if taxable_income <= 700000.0:
            rebate = min(tax, 25000.0)

        tax_after_rebate = max(0.0, tax - rebate)
        cess = tax_after_rebate * 0.04
        total_tax = tax_after_rebate + cess

        return {
            "regime": "New Regime",
            "gross_salary": gross_salary,
            "exemptions": round(std_deduction, 2),
            "total_deductions": 0.0,
            "taxable_income": round(taxable_income, 2),
            "base_tax": round(tax, 2),
            "rebate_87a": round(rebate, 2),
            "cess": round(cess, 2),
            "total_tax_liability": round(total_tax, 2)
        }

    def compare_regimes(self, gross_salary, **old_regime_kwargs):
        """Compares Old vs New Regime and recommends optimal strategy."""
        old_res = self.calculate_old_regime_tax(gross_salary, **old_regime_kwargs)
        new_res = self.calculate_new_regime_tax(gross_salary)

        diff = round(abs(old_res["total_tax_liability"] - new_res["total_tax_liability"]), 2)
        
        if old_res["total_tax_liability"] < new_res["total_tax_liability"]:
            recommended = "Old Regime"
            savings = diff
        elif new_res["total_tax_liability"] < old_res["total_tax_liability"]:
            recommended = "New Regime"
            savings = diff
        else:
            recommended = "Equal (Either Regime)"
            savings = 0.0

        return {
            "recommended_regime": recommended,
            "tax_savings": savings,
            "old_regime": old_res,
            "new_regime": new_res
        }
