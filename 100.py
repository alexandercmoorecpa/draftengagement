import streamlit as st
from fpdf import FPDF
from datetime import date
from io import BytesIO

# =========================================================
# 1. YOUR PROFESSIONAL DETAILS (EDIT THESE BRACKETS)
# =========================================================
FIRM_NAME = "[YOUR FIRM NAME HERE]"
FIRM_ADDRESS = "[Street Address, City, MD, Zip]"
FIRM_CONTACT = "Phone: [Phone] | Email: [Email]"
MD_LICENSE_NUM = "[Your Individual License #]"
MD_PERMIT_NUM = "[Your Firm Permit #]"
# =========================================================

class CPALetter(FPDF):
    def __init__(self, logo_data=None):
        super().__init__()
        self.logo_data = logo_data

    def header(self):
        if self.logo_data:
            # Place logo (x=10, y=8, width=35mm)
            self.image(self.logo_data, x=10, y=8, w=35)
            self.set_x(50) 
        
        self.set_font("Arial", "B", 14)
        align = "L" if not self.logo_data else "R"
        self.cell(0, 8, FIRM_NAME, 0, 1, align)
        self.set_font("Arial", "", 9)
        self.cell(0, 5, FIRM_ADDRESS, 0, 1, align)
        self.cell(0, 5, FIRM_CONTACT, 0, 1, align)
        self.ln(15)

    def footer(self):
        self.set_y(-25)
        self.set_font("Arial", "I", 8)
        self.cell(0, 5, f"Maryland License Number: {MD_LICENSE_NUM}", 0, 1, "C")
        self.cell(0, 5, f"Maryland Permit Number: {MD_PERMIT_NUM}", 0, 1, "C")
        self.set_font("Arial", "", 8)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")

    def section_title(self, title):
        self.set_font("Arial", "B", 11)
        self.cell(0, 10, title, 0, 1, "L")

    def section_body(self, text):
        self.set_font("Arial", "", 10)
        self.multi_cell(0, 5, text)
        self.ln(3)

# --- STREAMLIT USER INTERFACE ---
st.set_page_config(page_title="MD CPA Engagement Generator", layout="centered")

st.title("⚖️ MD CPA Engagement Letter Generator")

# Sidebar for Logo and Options
st.sidebar.header("Settings")
uploaded_logo = st.sidebar.file_uploader("Upload Firm Logo (PNG/JPG)", type=["png", "jpg", "jpeg"])
is_joint = st.sidebar.checkbox("Joint Filers (2 Signatures)", value=False)

with st.form("engagement_data"):
    st.subheader("Client Information")
    col1, col2 = st.columns(2)
    with col1:
        client_name = st.text_input("Primary Client Name", "John Doe")
        tax_year = st.selectbox("Tax Year", ["2024", "2025", "2026"])
    with col2:
        client_address = st.text_input("Client Address", "123 Main St, Annapolis, MD")
        letter_date = date.today().strftime("%B %d, %Y")
    
    spouse_name = ""
    if is_joint:
        spouse_name = st.text_input("Spouse/Second Filer Name", "Jane Doe")

    st.write("---")
    st.subheader("Scope of Services")
    s1 = st.checkbox("Federal Individual Income Tax Return (Form 1040)", value=True)
    s2 = st.checkbox("Maryland State Income Tax Return", value=True)
    s3 = st.checkbox("Business Tax Returns (1120/1065)")
    s4 = st.checkbox("Tax Planning and Consultations")
    
    st.write("---")
    st.subheader("Billing & Terms")
    fee_type = st.radio("Fee Structure", ["Fixed Fee", "Hourly Rate", "Estimated Range"])
    fee_amount = st.text_input("Amount or Details", "$500.00")

    generate_btn = st.form_submit_button("Generate Engagement Letter")

# --- PDF LOGIC ---
if generate_btn:
    logo_bytes = None
    if uploaded_logo:
        logo_bytes = BytesIO(uploaded_logo.getvalue())

    pdf = CPALetter(logo_data=logo_bytes)
    pdf.add_page()
    
    # Opening
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 5, f"Date: {letter_date}", 0, 1)
    target = f"{client_name} & {spouse_name}" if is_joint else client_name
    pdf.cell(0, 5, f"To: {target}", 0, 1)
    pdf.cell(0, 5, f"Address: {client_address}", 0, 1)
    pdf.ln(5)
    pdf.section_body(f"This letter confirms the terms of our engagement for the {tax_year} tax year.")

    # 1. Scope
    pdf.section_title("1. Scope of Services")
    services = [s for s, checked in {
        "Federal 1040": s1, "Maryland State Return": s2, 
        "Business Tax Returns": s3, "Tax Planning": s4
    }.items() if checked]
    
    scope_text = f"We will prepare the following: {', '.join(services)}. "
    scope_text += "We will not audit or verify the data you submit. Our work is limited to the services explicitly stated."
    pdf.section_body(scope_text)

    # 2. Responsibilities
    pdf.section_title("2. Your Responsibilities")
    pdf.section_body("You agree to provide complete information. Per AICPA SSTS No. 1, we rely on your data without verification unless it appears inconsistent. You must maintain records to support all positions.")

    # 3. Confidentiality
    pdf.section_title("3. Confidentiality & Security")
    pdf.section_body("We maintain strict confidentiality under Maryland regulations. Please use our Secure Portal for all document transmissions.")

    # 4. Fees
    pdf.section_title("4. Fees")
    pdf.section_body(f"Our fee is {fee_type}: {fee_amount}. Payment is due before filing.")

    # 5. Limitation of Liability
    pdf.section_title("5. Limitation of Liability")
    pdf.section_body("Our liability is limited to the fees paid for these specific services.")

    # 6. Acceptance
    pdf.section_title("6. Acceptance")
    pdf.section_body("Signatures below confirm your agreement to these terms:")
    
    pdf.ln(10)
    # Signature 1
    pdf.cell(0, 10, "_________________________________          __________", 0, 1)
    pdf.cell(0, 5, f"{client_name} (Signature)                          Date", 0, 1)
    
    # Signature 2 (Optional)
    if is_joint:
        pdf.ln(5)
        pdf.cell(0, 10, "_________________________________          __________", 0, 1)
        pdf.cell(0, 5, f"{spouse_name} (Signature)                          Date", 0, 1)

    # --- THE FIX: Convert bytearray to bytes for Streamlit ---
    pdf_output = bytes(pdf.output())
    
    st.write("---")
    st.success("✅ Letter Ready for Download")
    st.download_button(
        label="📥 Download PDF",
        data=pdf_output,
        file_name=f"Engagement_{client_name.replace(' ', '_')}.pdf",
        mime="application/pdf"
    )