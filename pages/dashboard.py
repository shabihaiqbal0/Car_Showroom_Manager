import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from database import get_stats, get_customers, get_payments, get_overdue_payments

st.set_page_config(page_title="Dashboard | Car Showroom", page_icon="📊", layout="wide")

# ── Inline CSS (inherits global, but pages need their own page_config) ────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg,#0f172a 0%,#1e293b 100%);
    }
    section[data-testid="stSidebar"] * { color:#e2e8f0 !important; }
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg,#1e293b,#0f172a);
        border:1px solid #334155; border-radius:12px; padding:1rem 1.2rem;
    }
    div[data-testid="metric-container"] label { color:#94a3b8 !important; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color:#38bdf8 !important; font-size:1.8rem !important; font-weight:700 !important;
    }
    .main .block-container { background-color:#0f172a; padding-top:2rem; }
    h1,h2,h3 { color:#f8fafc !important; }
    hr { border-color:#334155; }
    .stDataFrame { border-radius:10px; overflow:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Page Header ───────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="background:linear-gradient(135deg,#1e3a5f,#0f172a);
                border:1px solid #334155;border-radius:14px;
                padding:1.8rem 2rem;margin-bottom:1.5rem;">
        <h1 style="margin:0;font-size:2rem;">📊 Dashboard</h1>
        <p style="color:#64748b;margin:0.3rem 0 0;">
            Real-time overview of your showroom performance
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Stats ─────────────────────────────────────────────────────────────────────
stats = get_stats()

c1, c2, c3, c4 = st.columns(4)
c1.metric("👥 Total Customers", stats["total_customers"])
c2.metric("💰 Revenue Collected", f"Rs {stats['total_revenue']:,.0f}")
c3.metric("⏳ Pending Amount", f"Rs {stats['pending_amount']:,.0f}")
c4.metric("🚨 Overdue Payments", stats["overdue_count"])

st.markdown("---")

# ── Recent Customers ──────────────────────────────────────────────────────────
st.subheader("👥 Recent Customers")
customers = get_customers()
if customers:
    df = pd.DataFrame(customers)
    display_cols = {
        "name": "Customer",
        "phone": "Phone",
        "car_name": "Car",
        "total_price": "Total (Rs)",
        "advance_payment": "Advance (Rs)",
        "installment_amount": "Installment (Rs)",
        "installments_paid": "Paid",
        "installments_total": "Total",
        "next_due_date": "Next Due",
    }
    df_show = df[[c for c in display_cols if c in df.columns]].rename(columns=display_cols)
    df_show = df_show.head(10)
    st.dataframe(df_show, use_container_width=True, hide_index=True)
else:
    st.info("No customers yet. Add one from the **Customers** page.")

st.markdown("---")

# ── Overdue Payments ──────────────────────────────────────────────────────────
st.subheader("🚨 Overdue Payments")
overdue = get_overdue_payments()
if overdue:
    df_od = pd.DataFrame(overdue)
    display_od = {
        "customer_name": "Customer",
        "phone": "Phone",
        "car_name": "Car",
        "amount": "Amount (Rs)",
        "due_date": "Due Date",
    }
    df_od_show = df_od[[c for c in display_od if c in df_od.columns]].rename(columns=display_od)
    st.dataframe(df_od_show, use_container_width=True, hide_index=True)
else:
    st.success("✅ No overdue payments!")

st.markdown("---")

# ── Revenue Chart ─────────────────────────────────────────────────────────────
st.subheader("📈 Revenue by Customer")
all_payments = get_payments()
if all_payments:
    df_pay = pd.DataFrame(all_payments)
    paid_df = df_pay[df_pay["status"] == "Paid"].copy() if "status" in df_pay.columns else pd.DataFrame()
    if not paid_df.empty and "customer_name" in paid_df.columns:
        chart_data = paid_df.groupby("customer_name")["amount"].sum().reset_index()
        chart_data.columns = ["Customer", "Revenue (Rs)"]
        st.bar_chart(chart_data.set_index("Customer"))
    else:
        st.info("No paid payments recorded yet.")
else:
    st.info("No payment data available yet.")
