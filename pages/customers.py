import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import (
    add_customer,
    get_customers,
    delete_customer,
    add_payment,
)

st.set_page_config(page_title="Customers | Car Showroom", page_icon="👥", layout="wide")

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
        background:linear-gradient(135deg,#10b981,#059669);
        color:white;border:none;border-radius:8px;
        font-weight:600;padding:0.5rem 1.5rem;
        transition:all 0.2s;
    }
    .stButton>button:hover{
        background:linear-gradient(135deg,#34d399,#10b981);
        transform:translateY(-1px);
        box-shadow:0 4px 12px rgba(16,185,129,0.4);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div style="background:linear-gradient(135deg,#064e3b,#0f172a);
                border:1px solid #10b981;border-radius:14px;
                padding:1.8rem 2rem;margin-bottom:1.5rem;">
        <h1 style="margin:0;font-size:2rem;">👥 Customers</h1>
        <p style="color:#6ee7b7;margin:0.3rem 0 0;">
            Add, view and manage customer installment records
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_add, tab_list = st.tabs(["➕ Add Customer", "📋 All Customers"])

# ─────────────────────────── ADD CUSTOMER ────────────────────────────────────
with tab_add:
    st.subheader("Add New Customer")

    with st.form("add_customer_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            name  = st.text_input("👤 Customer Name *", placeholder="e.g. Ali Hassan")
            phone = st.text_input("📞 Phone Number *", placeholder="e.g. 0300-1234567")
            car   = st.text_input("🚗 Car Name / Model *", placeholder="e.g. Toyota Corolla 2024")

        with col2:
            total_price = st.number_input(
                "💰 Total Car Price (Rs) *", min_value=0.0, step=10000.0, format="%.0f"
            )
            advance = st.number_input(
                "💵 Advance Payment (Rs)", min_value=0.0, step=5000.0, format="%.0f"
            )

        st.markdown("**Installment Details**")
        col3, col4 = st.columns(2)

        with col3:
            installments_total = st.number_input(
                "🔢 Number of Installments", min_value=1, max_value=120, value=12, step=1
            )
            first_due = st.date_input(
                "📅 First Installment Due Date",
                value=date.today() + timedelta(days=30),
            )

        with col4:
            remaining = max(total_price - advance, 0.0)
            auto_installment = remaining / installments_total if installments_total > 0 else 0
            installment_amount = st.number_input(
                "💳 Monthly Installment (Rs)",
                min_value=0.0,
                value=float(auto_installment),
                step=500.0,
                format="%.0f",
                help="Auto-calculated from remaining balance. You can override.",
            )

        submitted = st.form_submit_button("✅ Add Customer", use_container_width=True)

    if submitted:
        # Validation
        errors = []
        if not name.strip():
            errors.append("Customer name is required.")
        if not phone.strip():
            errors.append("Phone number is required.")
        if not car.strip():
            errors.append("Car name is required.")
        if total_price <= 0:
            errors.append("Total price must be greater than zero.")
        if advance > total_price:
            errors.append("Advance cannot exceed total price.")

        if errors:
            for e in errors:
                st.error(f"❌ {e}")
        else:
            # Save customer
            cust_id = add_customer(
                name=name.strip(),
                phone=phone.strip(),
                car=car.strip(),
                total_price=total_price,
                advance=advance,
                installment=installment_amount,
                installments_total=int(installments_total),
                due_date=str(first_due),
            )

            # Auto-generate payment schedule
            from dateutil.relativedelta import relativedelta  # type: ignore
            try:
                for i in range(int(installments_total)):
                    due = first_due + relativedelta(months=i)
                    add_payment(
                        customer_id=cust_id,
                        amount=installment_amount,
                        due_date=str(due),
                        status="Pending",
                        notes=f"Installment {i+1} of {int(installments_total)}",
                    )
            except ImportError:
                # Fallback: add only the first payment if dateutil not installed
                add_payment(
                    customer_id=cust_id,
                    amount=installment_amount,
                    due_date=str(first_due),
                    status="Pending",
                    notes="Installment 1",
                )

            st.success(
                f"✅ **{name}** added successfully! "
                f"{int(installments_total)} installment(s) scheduled."
            )
            st.balloons()

# ─────────────────────────── ALL CUSTOMERS ───────────────────────────────────
with tab_list:
    st.subheader("All Customers")

    customers = get_customers()

    if not customers:
        st.info("No customers yet. Go to **Add Customer** to get started.")
    else:
        df = pd.DataFrame(customers)

        # Search
        search = st.text_input("🔍 Search by name, phone or car", "")
        if search:
            mask = (
                df["name"].str.contains(search, case=False, na=False)
                | df["phone"].str.contains(search, case=False, na=False)
                | df["car_name"].str.contains(search, case=False, na=False)
            )
            df = df[mask]

        col_map = {
            "id": "ID",
            "name": "Customer",
            "phone": "Phone",
            "car_name": "Car",
            "total_price": "Total (Rs)",
            "advance_payment": "Advance (Rs)",
            "installment_amount": "Inst. (Rs)",
            "installments_paid": "Paid",
            "installments_total": "Total Inst.",
            "next_due_date": "Next Due",
        }
        df_show = df[[c for c in col_map if c in df.columns]].rename(columns=col_map)
        st.dataframe(df_show, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("🗑️ Delete Customer")

        cust_names = {c["id"]: f"{c['name']} ({c['car_name']})" for c in customers}
        del_id = st.selectbox(
            "Select customer to delete",
            options=list(cust_names.keys()),
            format_func=lambda x: cust_names[x],
        )
        if st.button("🗑️ Delete Selected Customer", type="secondary"):
            delete_customer(del_id)
            st.warning(f"Customer **{cust_names[del_id]}** deleted.")
            st.rerun()
