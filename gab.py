import smtplib
import pandas as pd
import streamlit as st
from email.message import EmailMessage
from datetime import datetime

# ═════════════════ CONFIGURATION ═════════════════
SENDER_EMAIL = "garryboypepito71@gmail.com"
SENDER_PASSWORD = "fhyv cimp gync wjmj"

RECEIVER_EMAILS = [
    "garryboypepito2004@gmail.com",
    "garryboypepito08@gmail.com",
    "pepitoanita52@gmail.com",
    "ailyn_peps0678@yahoo.com"
]
# ═════════════════════════════════════════════════

# --- EMERALD UI STYLING ---
st.set_page_config(page_title="AILYN PAYROLL PRO", layout="centered")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700;900&display=swap');
    .stApp { 
        background: linear-gradient(rgba(0,0,0,0.8), rgba(0,0,0,0.8)), 
                    url('https://images.unsplash.com/photo-1504307651254-35680f356dfd?q=80&w=2070&auto=format&fit=crop'); 
        background-size: cover; background-attachment: fixed; 
    }
    [data-testid="stVerticalBlock"] > div > [data-testid="stVerticalBlock"] { 
        background: rgba(16, 45, 30, 0.4) !important; 
        backdrop-filter: blur(15px); border-radius: 30px; padding: 40px;
        border: 1px solid rgba(52, 211, 153, 0.3) !important; 
    }
    .stButton>button { 
        background: rgba(52, 211, 153, 0.1) !important; color: #34d399 !important; 
        border: 1px solid rgba(52, 211, 153, 0.4) !important;
        height: 50px !important; border-radius: 12px !important;
        font-weight: 900 !important; width: 100%;
    }
    .data-card {
        background: rgba(255, 255, 255, 0.05); padding: 15px; 
        border-radius: 10px; border-left: 4px solid #34d399; margin-bottom: 10px;
    }
    .expense-card { border-left: 4px solid #f87171; }
    </style>
    """, unsafe_allow_html=True)

# --- SESSION STATES ---
if 'payroll_list' not in st.session_state: st.session_state.payroll_list = []
if 'expense_list' not in st.session_state: st.session_state.expense_list = []

def generate_html_receipt(workers, expenses):
    date_str = datetime.now().strftime("%B %d, %Y | %I:%M %p")
    total_net = sum(r['Net Pay'] for r in workers)
    total_exp = sum(e['Amount'] for e in expenses)
    grand_total = total_net + total_exp
    
    worker_rows = "".join([f"""
        <tr>
            <td style="padding:10px; border-bottom:1px solid #eee;">{r['Worker']}</td>
            <td style="padding:10px; border-bottom:1px solid #eee; text-align:center;">{r['Days']}</td>
            <td style="padding:10px; border-bottom:1px solid #eee; text-align:right;">({r['CA']:,.2f})</td>
            <td style="padding:10px; border-bottom:1px solid #eee; text-align:right; font-weight:bold;">{r['Net Pay']:,.2f}</td>
        </tr>
    """ for r in workers])

    expense_rows = "".join([f"""
        <tr>
            <td colspan="3" style="padding:10px; border-bottom:1px solid #eee; color:#555;">{e['Description']}</td>
            <td style="padding:10px; border-bottom:1px solid #eee; text-align:right; font-weight:bold;">{e['Amount']:,.2f}</td>
        </tr>
    """ for e in expenses])

    html = f"""
    <div style="max-width: 800px; margin: auto; background: white; border-top: 10px solid #1b5e20; padding: 40px; border-radius: 8px; font-family: sans-serif;">
        <h1 style="color: #1b5e20; margin: 0;">AILYN CONSTRUCTION</h1>
        <p style="color: #666;">Labor & Expense Report | {date_str}</p>
        
        <h3 style="color:#1b5e20; border-bottom:2px solid #eee;">WORKER PAYROLL</h3>
        <table style="width: 100%; border-collapse: collapse;">
            <tr style="background:#f4f4f4; font-size:12px;">
                <th style="padding:10px; text-align:left;">Name</th>
                <th style="padding:10px; text-align:center;">Days</th>
                <th style="padding:10px; text-align:right;">C.A.</th>
                <th style="padding:10px; text-align:right;">Net Pay</th>
            </tr>
            {worker_rows}
        </table>

        <h3 style="color:#1b5e20; border-bottom:2px solid #eee; margin-top:30px;">OTHER EXPENSES</h3>
        <table style="width: 100%; border-collapse: collapse;">
            {expense_rows}
        </table>

        <div style="background: #1b5e20; color: white; padding: 25px; margin-top: 30px; text-align: right; border-radius: 5px;">
            <span style="font-size: 14px;">GRAND TOTAL AMOUNT</span><br>
            <span style="font-size: 32px; font-weight: bold;">PHP {grand_total:,.2f}</span>
        </div>
        <p style="text-align: center; margin-top: 30px; font-weight: bold; color: #1b5e20;">
            THANK YOU FOR YOUR TIME TO SEE THIS EMAIL TAYLIN ❤️
        </p>
    </div>
    """
    return html, grand_total

# --- APP HEADER ---
st.markdown("<h1 style='text-align:center; color:white;'>👷 AILYN <span style='color:#34d399;'>PRO</span></h1>", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["👥 WORKER PAYROLL", "💸 OTHER EXPENSES"])

with tab1:
    with st.form("worker_form", clear_on_submit=True):
        name = st.text_input("WORKER NAME").upper()
        c1, c2, c3 = st.columns(3)
        days = c1.number_input("DAYS", min_value=0.0, step=0.5)
        rate = c2.selectbox("RATE", [800, 650, 500])
        ca = c3.number_input("CASH ADVANCE", min_value=0.0)
        if st.form_submit_button("ADD WORKER"):
            if name:
                st.session_state.payroll_list.append({
                    "Worker": name, "Days": days, "Rate": rate, "CA": ca, "Net Pay": (days * rate) - ca
                })
                st.rerun()

with tab2:
    with st.form("expense_form", clear_on_submit=True):
        desc = st.text_input("EXPENSE DESCRIPTION (e.g. Nails, Food, Gas)").upper()
        amt = st.number_input("AMOUNT", min_value=0.0)
        if st.form_submit_button("ADD EXPENSE"):
            if desc:
                st.session_state.expense_list.append({"Description": desc, "Amount": amt})
                st.rerun()

# --- DISPLAY LISTS ---
col_a, col_b = st.columns(2)
with col_a:
    st.write("### Workers")
    for item in st.session_state.payroll_list:
        st.markdown(f'<div class="data-card"><b>{item["Worker"]}</b><br>Net: ₱{item["Net Pay"]:,.2f}</div>', unsafe_allow_html=True)

with col_b:
    st.write("### Expenses")
    for item in st.session_state.expense_list:
        st.markdown(f'<div class="data-card expense-card"><b>{item["Description"]}</b><br>₱{item["Amount"]:,.2f}</div>', unsafe_allow_html=True)

# --- SENDING ACTIONS ---
st.markdown("---")
if st.button("🚀 SEND FULL REPORT TO TAYLIN"):
    if not st.session_state.payroll_list and not st.session_state.expense_list:
        st.error("No data to send!")
    else:
        html_report, total_val = generate_html_receipt(st.session_state.payroll_list, st.session_state.expense_list)
        try:
            msg = EmailMessage()
            msg['Subject'] = f"Ailyn Construction Report | PHP {total_val:,.2f}"
            msg['From'] = f"Ailyn Pro <{SENDER_EMAIL}>"
            msg['To'] = ", ".join(RECEIVER_EMAILS)
            msg.add_alternative(html_report, subtype='html')

            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.send_message(msg)
            st.success("✅ REPORT SENT TO TAYLIN!")
            st.download_button("📥 DOWNLOAD COPY", data=html_report, file_name="Construction_Report.html")
        except Exception as e:
            st.error(f"Error: {e}")

if st.button("🔄 RESET SYSTEM"):
    st.session_state.payroll_list = []
    st.session_state.expense_list = []
    st.rerun()