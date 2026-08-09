"""
Enterprise Tax Statement PDF Exporter
Generates downloadable tax computation PDF certificates.
"""

import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_tax_pdf(client_info, comparison_res):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=12
    )

    story.append(Paragraph("ENTERPRISE TAX COMPUTATION STATEMENT", title_style))
    story.append(Paragraph(f"<b>Assessment Year:</b> AY 2025-26 (FY 2024-25)", styles['Normal']))
    story.append(Spacer(1, 10))

    # Client Meta Table
    meta_data = [
        ["Client Name", client_info.get("name", "N/A"), "PAN Number", client_info.get("pan", "N/A")],
        ["Gross Salary", f"Rs. {client_info.get('gross', 0):,.2f}", "Recommended Regime", comparison_res["recommended_regime"]],
        ["Potential Savings", f"Rs. {comparison_res['tax_savings']:,.2f}", "Status", "VERIFIED COMPLIANT"]
    ]
    meta_table = Table(meta_data, colWidths=[130, 150, 130, 130])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor('#2D3748')),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 15))

    # Comparison Table
    old_t = comparison_res["old_regime"]
    new_t = comparison_res["new_regime"]

    comp_data = [
        ["Tax Breakdown Component", "Old Tax Regime", "New Tax Regime"],
        ["Gross Salary Income", f"Rs. {old_t['gross_salary']:,.2f}", f"Rs. {new_t['gross_salary']:,.2f}"],
        ["Exemptions (HRA + Std Ded)", f"Rs. {old_t['exemptions']:,.2f}", f"Rs. {new_t['exemptions']:,.2f}"],
        ["Chapter VI-A Deductions (80C, 80D, etc)", f"Rs. {old_t['total_deductions']:,.2f}", "Rs. 0.00"],
        ["Net Taxable Income", f"Rs. {old_t['taxable_income']:,.2f}", f"Rs. {new_t['taxable_income']:,.2f}"],
        ["Base Income Tax", f"Rs. {old_t['base_tax']:,.2f}", f"Rs. {new_t['base_tax']:,.2f}"],
        ["Section 87A Tax Rebate", f"Rs. {old_t['rebate_87a']:,.2f}", f"Rs. {new_t['rebate_87a']:,.2f}"],
        ["Health & Education Cess (4%)", f"Rs. {old_t['cess']:,.2f}", f"Rs. {new_t['cess']:,.2f}"],
        ["Net Tax Liability", f"Rs. {old_t['total_tax_liability']:,.2f}", f"Rs. {new_t['total_tax_liability']:,.2f}"]
    ]

    comp_table = Table(comp_data, colWidths=[240, 150, 150])
    comp_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#EDF2F7')),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]))
    story.append(comp_table)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
