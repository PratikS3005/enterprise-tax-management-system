"""
Enterprise Form 16 Structured Parser & Audit Validator
"""

import re

class Form16Parser:
    def __init__(self):
        pass

    @staticmethod
    def validate_pan(pan):
        """Validates Indian PAN syntax (5 letters, 4 digits, 1 letter)."""
        if not pan or not isinstance(pan, str):
            return False
        pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$"
        return bool(re.match(pattern, pan.upper().strip()))

    def parse_and_validate(self, data_dict):
        """Parses Form 16 payload and generates data audit warnings."""
        pan = data_dict.get("pan", "").upper().strip()
        gross_salary = float(data_dict.get("gross_salary", 0.0))
        tds_deducted = float(data_dict.get("tds_deducted", 0.0))
        claimed_80c = float(data_dict.get("sec_80c", 0.0))

        flags = []
        is_valid_pan = self.validate_pan(pan)
        
        if not is_valid_pan:
            flags.append("INVALID_PAN: Form 16 PAN structure does not match standard 10-character alphanumeric format.")

        if claimed_80c > 150000.0:
            flags.append(f"EXCESS_80C_CLAIM: Claimed 80C amount (₹{claimed_80c:,.2f}) exceeds statutory cap of ₹1,50,000. Capped automatically.")

        if gross_salary <= 0:
            flags.append("ZERO_GROSS_SALARY: Gross salary must be greater than zero.")

        return {
            "is_pan_valid": is_valid_pan,
            "pan": pan,
            "gross_salary": gross_salary,
            "tds_deducted": tds_deducted,
            "capped_80c": min(150000.0, max(0.0, claimed_80c)),
            "compliance_flags": flags
        }
