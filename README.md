# Enterprise Tax Management & Compliance System 💼

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![PyTest](https://img.shields.io/badge/PyTest-Unit%20Tests-green.svg)](https://docs.pytest.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20Portal-red.svg)](https://streamlit.io/)
[![ReportLab](https://img.shields.io/badge/ReportLab-PDF%20Generation-purple.svg)]()

An enterprise-grade Income Tax computation engine and compliance management platform built for Indian Tax Code rules (**FY 2024-25 / AY 2025-26**).

Features an automated **Old vs. New Tax Regime Comparative Engine**, Section 10(13A) HRA calculator, Section 80 Chapter VI-A deduction verifier, Form 16 audit validator, SQLite client record database, and PDF tax statement exporter.

---

## 🌟 Key Architecture & Features

```mermaid
flowchart TD
    INPUT[Client Salary & Deductions\nGross, Basic, HRA, 80C, 80D] --> ENGINE[Enterprise Tax Engine\ntax_engine.py]
    
    ENGINE --> OLD[Old Regime Computation\nSlabs 5%, 20%, 30% + 80C/80D/HRA]
    ENGINE --> NEW[New Regime Computation\nBudget 2024 Slabs 5-30% + 75k Std Ded]
    
    OLD --> COMP[Regime Optimizer & Savings Engine]
    NEW --> COMP
    
    COMP --> DB[(SQLite Database\ntax_clients.db)]
    COMP --> PORTAL[Streamlit Interactive Web Portal]
    COMP --> PDF[ReportLab PDF Certificate Exporter]
```

### 1. Old vs. New Regime Tax Optimization Engine
- **Old Tax Regime**: Calculates Section 10(13A) HRA exemption ($\min(\text{Actual HRA}, \text{Rent Paid} - 10\% \text{Basic}, 50\%/40\% \text{Basic})$), ₹50,000 standard deduction, Chapter VI-A deductions (80C, 80D, 80CCD(1B), 80TTA), and Section 87A tax rebate up to ₹5 Lakh taxable income.
- **New Tax Regime**: Applies Budget 2024 slab rates (0-3L 0%, 3-7L 5%, 7-10L 10%, 10-12L 15%, 12-15L 20%, >15L 30%), ₹75,000 standard deduction, and Section 87A rebate up to ₹7 Lakh taxable income.
- **Regime Comparison**: Automatically calculates exact net tax liabilities under both regimes and recommends the tax-saving choice.

### 2. Form 16 Structured Audit Validator
- Validates Indian PAN syntax (`^[A-Z]{5}[0-9]{4}[A-Z]{1}$`), caps excess 80C claims at ₹1.5L, and flags compliance risks.

### 3. Client Database & PDF Certificate Exporter
- Persists client tax filings in an SQLite database and generates downloadable PDF tax computation certificates using `ReportLab`.

---

## 📁 Repository Structure

```
enterprise-tax-management-system/
├── src/
│   ├── core/
│   │   ├── tax_engine.py       # Core tax slab & regime comparative engine
│   │   └── form16_parser.py    # Form 16 parser & PAN validation audit logic
│   ├── storage/
│   │   └── db_manager.py       # SQLite database manager for client filings
│   ├── utils/
│   │   └── pdf_generator.py    # ReportLab PDF tax statement exporter
│   └── app.py                  # Streamlit web portal
├── tests/
│   └── test_tax_engine.py      # PyTest unit test suite
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚡ Quickstart & Testing Guide

### 1. Installation
```bash
git clone https://github.com/PratikS3005/enterprise-tax-management-system.git
cd enterprise-tax-management-system
pip install -r requirements.txt
```

### 2. Run PyTest Unit Tests
Execute the unit test suite to verify tax slab computations, rebate rules, and HRA exemption math:
```bash
pytest tests/
```

### 3. Launch Web Dashboard
```bash
streamlit run src/app.py
```
Open `http://localhost:8501` to use the interactive tax calculator, compare regimes, and export PDF statements.

---

## 📄 License & Attribution
Developed by **Pratik Sawant** as an enterprise software engineering portfolio project demonstrating financial compliance logic, unit testing, SQLite storage, and web application architecture.
