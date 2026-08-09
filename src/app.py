"""
Enterprise Income Tax & Compliance Management System - Web Portal
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.core.tax_engine import TaxEngine
from src.core.form16_parser import Form16Parser
from src.storage.db_manager import DatabaseManager
from src.utils.pdf_generator import generate_tax_pdf

# Page Config
st.set_page_config(
    page_title="Enterprise Tax & Compliance Management System",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .tax-header {
        background: linear-gradient(90deg, #1A365D 0%, #2B6CB0 100%);
        padding: 22px;
        border-radius: 10px;
        color: white;
        margin-bottom: 25px;
    }
    .tax-header h1 { color: white; margin: 0; font-size: 26px; font-weight: 700; }
    .tax-header p { color: #E2E8F0; margin: 5px 0 0 0; font-size: 14px; }
    .stMetric { background-color: #F7FAFC; border-radius: 8px; padding: 15px; border-left: 4px solid #3182CE; }
</style>
""", unsafe_allow_html=True)

# App Header
st.markdown("""
<div class="tax-header">
    <h1>💼 Enterprise Tax Management & Compliance System</h1>
    <p>Indian Income Tax (FY 2024-25 / AY 2025-26) — Old vs. New Tax Regime Optimization & Client Audit Database</p>
</div>
""", unsafe_allow_html=True)

tax_engine = TaxEngine()
db_manager = DatabaseManager()
parser = Form16Parser()

# Tabs Navigation
tab1, tab2, tab3 = st.tabs([
    "🧮 Interactive Tax Engine & Regime Comparator",
    "📄 Form 16 Structured Audit Parser",
    "📂 Client Tax Records & PDF Exporter"
])

with tab1:
    st.subheader("Income & Deduction Inputs")
    
    col_in1, col_in2, col_in3 = st.columns(3)
    
    with col_in1:
        st.markdown("#### 💵 Salary Breakdown")
        gross_salary = st.number_input("Gross Annual Salary (₹)", min_value=0.0, value=1400000.0, step=25000.0)
        basic_salary = st.number_input("Basic Salary (₹)", min_value=0.0, value=600000.0, step=10000.0)
        actual_hra = st.number_input("Actual HRA Received (₹)", min_value=0.0, value=240000.0, step=10000.0)
        rent_paid = st.number_input("Annual Rent Paid (₹)", min_value=0.0, value=240000.0, step=10000.0)
        is_metro = st.checkbox("Residing in Metro City (Delhi, Mumbai, Kolkata, Chennai)", value=True)

    with col_in2:
        st.markdown("#### 🛡️ Section 80 Deductions (Old Regime)")
        sec_80c = st.number_input("Section 80C (EPF, LIC, ELSS, PPF) (Max ₹1.5L)", min_value=0.0, max_value=150000.0, value=150000.0, step=5000.0)
        sec_80d = st.number_input("Section 80D Medical Insurance (Max ₹75k)", min_value=0.0, max_value=75000.0, value=25000.0, step=5000.0)
        sec_80nps = st.number_input("Section 80CCD(1B) NPS (Max ₹50k)", min_value=0.0, max_value=50000.0, value=50000.0, step=5000.0)
        sec_80tta = st.number_input("Section 80TTA Savings Interest (Max ₹10k)", min_value=0.0, max_value=10000.0, value=10000.0, step=1000.0)

    with col_in3:
        st.markdown("#### 👤 Client Profile (Optional Save)")
        client_name = st.text_input("Client Full Name", value="Pratik Sawant")
        client_pan = st.text_input("Client PAN Number", value="ABCDE1234F")
        client_email = st.text_input("Client Email", value="sawantpratik785@gmail.com")

    # Compute Comparative Results
    res = tax_engine.compare_regimes(
        gross_salary=gross_salary,
        basic_salary=basic_salary,
        actual_hra=actual_hra,
        rent_paid=rent_paid,
        is_metro=is_metro,
        sec_80c=sec_80c,
        sec_80d=sec_80d,
        sec_80nps=sec_80nps,
        sec_80tta=sec_80tta
    )

    st.markdown("---")
    st.subheader("⚖️ Old vs. New Regime Comparison Result")
    
    col_res1, col_res2, col_res3 = st.columns(3)
    old_tax = res["old_regime"]["total_tax_liability"]
    new_tax = res["new_regime"]["total_tax_liability"]
    
    with col_res1:
        st.metric("Old Regime Tax Liability", f"₹{old_tax:,.2f}")
    with col_res2:
        st.metric("New Regime Tax Liability", f"₹{new_tax:,.2f}")
    with col_res3:
        st.success(f"💡 Recommended: **{res['recommended_regime']}**\n(Potential Savings: ₹{res['tax_savings']:,.2f})")

    # Bar chart comparison
    df_comp = pd.DataFrame([
        {"Regime": "Old Regime", "Tax Liability": old_tax, "Taxable Income": res["old_regime"]["taxable_income"]},
        {"Regime": "New Regime", "Tax Liability": new_tax, "Taxable Income": res["new_regime"]["taxable_income"]}
    ])
    
    fig_comp = px.bar(
        df_comp,
        x="Regime",
        y="Tax Liability",
        color="Regime",
        text_auto=",.2f",
        title="Tax Liability Comparison (₹)",
        color_discrete_map={"Old Regime": "#2B6CB0", "New Regime": "#319795"}
    )
    st.plotly_chart(fig_comp, use_container_width=True)

    # Save to DB Button
    if st.button("💾 Save Client Tax Filing Record to Database"):
        db_manager.save_client(
            pan=client_pan,
            name=client_name,
            email=client_email,
            ay="AY 2025-26",
            gross=gross_salary,
            basic=basic_salary,
            hra=actual_hra,
            rent=rent_paid,
            s80c=sec_80c,
            s80d=sec_80d,
            s80nps=sec_80nps,
            s80tta=sec_80tta,
            rec_regime=res["recommended_regime"],
            savings=res["tax_savings"]
        )
        st.success("✅ Client tax filing record saved to SQLite database successfully!")

with tab2:
    st.subheader("Form 16 JSON Payload Audit Simulator")
    st.markdown("Simulate parsing Form 16 salary certificates and running compliance audit checks.")
    
    sample_json = {
        "pan": client_pan,
        "gross_salary": gross_salary,
        "tds_deducted": 45000.0,
        "sec_80c": sec_80c
    }
    
    audit_res = parser.parse_and_validate(sample_json)
    
    c_aud1, c_aud2 = st.columns(2)
    with c_aud1:
        st.json(sample_json)
    with c_aud2:
        st.markdown("#### Audit & Compliance Result")
        st.write(f"**PAN Status:** {'✅ Valid Syntax' if audit_res['is_pan_valid'] else '❌ Invalid Syntax'}")
        st.write(f"**Capped Section 80C Claim:** ₹{audit_res['capped_80c']:,.2f}")
        
        if audit_res["compliance_flags"]:
            for flag in audit_res["compliance_flags"]:
                st.warning(f"⚠️ {flag}")
        else:
            st.success("✅ No audit compliance flags detected.")

with tab3:
    st.subheader("Client Tax Records & Downloadable PDF Statements")
    df_clients = db_manager.fetch_all_clients()
    
    if not df_clients.empty:
        st.dataframe(df_clients, use_container_width=True)
    else:
        st.info("No saved client records found yet. Use Tab 1 to calculate and save client filings.")

    st.markdown("#### Download PDF Tax Statement")
    pdf_bytes = generate_tax_pdf(
        {"name": client_name, "pan": client_pan, "gross": gross_salary},
        res
    )
    st.download_button(
        label="📥 Download Tax Computation Certificate (.pdf)",
        data=pdf_bytes,
        file_name=f"Tax_Computation_{client_pan}.pdf",
        mime="application/pdf"
    )

st.markdown("---")
st.caption("Developed by Pratik Sawant | Enterprise Tax Management Engine | Python, PyTest, Streamlit & SQLite")
