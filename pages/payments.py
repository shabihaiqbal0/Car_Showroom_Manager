import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import (
    get_payments,
    get_overdue_payments,
    get_upcoming_payments,
    mark_payment_paid,
    get_customers,
    add_payment,
)

st.set_page_config(page_title="Payments | Car Showroom", page_icon="💳", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html,body,[class*="css"]{font-family:'Inter',sans-serif;}
    section[data-testid="stSidebar"]{background:linear-gradient(180deg,#0f172a,#1e293b);}
    section[data-testid="stSidebar"] *{color:#e2e8f0 !important;}
    .main .block-container{background-color:#0f172a;padding-top:2rem;}
    h1,h2,h3{color:#f8fafc !important;}
    hr{border-color:#334155;}
    .stDataFrame{border-radius:10px;overflow:hidden;}
    .stButton>button{
        background:linear-gradient(135deg,#f97316,#ea580c);
        color:white;border:none;border-radius:8px;
        font-weight:600;padding:0.5rem 1.5rem;transition:all 0.2s;
    }
    .stButton>button:hover{
        background:linear-gradient(135deg,#fb923c,#f97316);
        transform:translateY(-1px);
        box-shadow:0 4px 12px rgba(249,115,22,0.4);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div style="background:linear-gradient(135deg,#431407,#0f172a);
                border:1px solid #f97316;border-radius:14px;
                padding:1.8rem 2rem;margin-bottom:1.5rem;">
        <h1 style="margin:0;font-size:2rem;">💳 Payments & Reminders</h1>
        <p style="color:#fdba74;margin:0.3rem 0 0;">
            Track installments, mark payments and manage reminders
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_overdue, tab_upcoming, tab_all, tab_add, tab_mark = st.tabs(
    ["🚨 Overdue", "📅 Upcoming (30 days)", "📋 All Payments", "➕ Add Payment", "✅ Mark Paid"]
)

# ─────────────────────────── OVERDUE ─────────────────────────────────────────
with tab_overdue:
    overdue = get_overdue_payments()
    if overdue:
        df = pd.DataFrame(overdue)
        st.error(f"⚠️ {len(overdue)} overdue payment(s) found!")

        col_map = {
            "id": "Payment ID",
            "customer_name": "Customer",
            "phone": "Phone",
            "car_name": "Car",
            "amount": "Amount (Rs)",
            "due_date": "Due Date",
            "notes": "Notes",
        }
        df_show = df[[c for c in col_map if c in df.columns]].rename(columns=col_map)

        # Highlight overdue rows
        def highlight_overdue(row):
            return ["background-color: rgba(239,68,68,0.15); color: #fca5a5"] * len(row)

        st.dataframe(
            df_show.style.apply(highlight_overdue, axis=1),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("🎉 No overdue payments! All customers are up to date.")

# ─────────────────────────── UPCOMING ────────────────────────────────────────
with tab_upcoming:
    days_ahead = st.slider("Show payments due within (days)", 7, 90, 30, key="days_slider")
    upcoming = get_upcoming_payments(days_ahead)

    if upcoming:
        df = pd.DataFrame(upcoming)
        st.info(f"📅 {len(upcoming)} payment(s) due within {days_ahead} days.")

        col_map = {
            "id": "Payment ID",
            "customer_name": "Customer",
            "phone": "Phone",
            "car_name": "Car",
            "amount": "Amount (Rs)",
            "due_date": "Due Date",
            "notes": "Notes",
        }
        df_show = df[[c for c in col_map if c in df.columns]].rename(columns=col_map)

        def highlight_upcoming(row):
            return ["background-color: rgba(245,158,11,0.12); color: #fcd34d"] * len(row)

        st.dataframe(
            df_show.style.apply(highlight_upcoming, axis=1),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success(f"✅ No payments due in the next {days_ahead} days.")

# ─────────────────────────── ALL PAYMENTS ────────────────────────────────────
with tab_all:
    all_payments = get_payments()

    if all_payments:
        df = pd.DataFrame(all_payments)

        # Filter
        status_filter = st.selectbox(
            "Filter by Status", ["All", "Pending", "Paid"], key="status_filter"
        )
        if status_filter != "All":
            df = df[df["status"] == status_filter]

        search = st.text_input("🔍 Search by customer name or car", "", key="pay_search")
        if search and "customer_name" in df.columns:
            df = df[
                df["customer_name"].str.contains(search, case=False, na=False)
                | df["car_name"].str.contains(search, case=False, na=False)
            ]

        col_map = {
            "id": "Payment ID",
            "customer_name": "Customer",
            "phone": "Phone",
            "car_name": "Car",
            "amount": "Amount (Rs)",
            "due_date": "Due Date",
            "paid_date": "Paid Date",
            "status": "Status",
            "notes": "Notes",
        }
        df_show = df[[c for c in col_map if c in df.columns]].rename(columns=col_map)

        def color_status(val):
            if val == "Paid":
                return "color: #4ade80; font-weight: bold"
            elif val == "Pending":
                return "color: #fbbf24; font-weight: bold"
            return ""

        if "Status" in df_show.columns:
            st.dataframe(
                df_show.style.map(color_status, subset=["Status"]),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.dataframe(df_show, use_container_width=True, hide_index=True)

        paid_total = df[df["status"] == "Paid"]["amount"].sum() if "status" in df.columns else 0
        pend_total = df[df["status"] == "Pending"]["amount"].sum() if "status" in df.columns else 0
        c1, c2 = st.columns(2)
        c1.metric("✅ Paid (filtered)", f"Rs {paid_total:,.0f}")
        c2.metric("⏳ Pending (filtered)", f"Rs {pend_total:,.0f}")
    else:
        st.info("No payment records yet.")

# ─────────────────────────── ADD PAYMENT ─────────────────────────────────────
with tab_add:
    st.subheader("Add a Manual Payment Entry")

    customers = get_customers()
    if not customers:
        st.warning("No customers found. Add a customer first.")
    else:
        with st.form("add_payment_form", clear_on_submit=True):
            cust_map = {c["id"]: f"{c['name']} – {c['car_name']}" for c in customers}
            cust_id = st.selectbox(
                "👤 Select Customer",
                options=list(cust_map.keys()),
                format_func=lambda x: cust_map[x],
            )
            amount   = st.number_input("💰 Amount (Rs)", min_value=0.0, step=500.0, format="%.0f")
            due_date = st.date_input("📅 Due Date", value=date.today() + timedelta(days=30))
            status   = st.selectbox("📌 Status", ["Pending", "Paid"])
            notes    = st.text_input("📝 Notes (optional)", placeholder="e.g. Installment 3 of 12")

            submitted = st.form_submit_button("➕ Add Payment", use_container_width=True)

        if submitted:
            if amount <= 0:
                st.error("❌ Amount must be greater than zero.")
            else:
                add_payment(
                    customer_id=cust_id,
                    amount=amount,
                    due_date=str(due_date),
                    status=status,
                    notes=notes,
                )
                st.success("✅ Payment added successfully!")

# ─────────────────────────── MARK PAID ───────────────────────────────────────
with tab_mark:
    st.subheader("Mark a Payment as Paid")

    all_payments_raw = get_payments()
    pending = [p for p in all_payments_raw if p.get("status") == "Pending"]

    if not pending:
        st.success("🎉 No pending payments! Everything is settled.")
    else:
        pay_labels = {
            p["id"]: f"[#{p['id']}] {p.get('customer_name','?')} | "
                     f"{p.get('car_name','?')} | Rs {p['amount']:,.0f} | Due: {p['due_date']}"
            for p in pending
        }
        pay_id = st.selectbox(
            "Select pending payment",
            options=list(pay_labels.keys()),
            format_func=lambda x: pay_labels[x],
            key="mark_paid_select",
        )
        if st.button("✅ Mark as Paid", key="mark_paid_btn"):
            mark_payment_paid(pay_id)
            st.success(f"✅ Payment **#{pay_id}** marked as Paid!")
            st.rerun()
