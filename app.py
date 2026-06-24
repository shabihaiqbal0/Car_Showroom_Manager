import sys
import os

# ── Path fix: ensures pages can always import from project root ───────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st
from database import create_tables, get_stats

# ── Page Config — MUST be the very first Streamlit call ──────────────────────
st.set_page_config(
    page_title="Car Showroom Manager",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── DB Initialisation ─────────────────────────────────────────────────────────
create_tables()

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Dark sidebar gradient */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        color: #f1f5f9 !important;
    }
    div[data-testid="metric-container"] label {
        color: #94a3b8 !important;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }

    /* Main content background */
    .main .block-container {
        padding-top: 2rem;
        background-color: #0f172a;
    }
    .stApp {
        background-color: #0f172a;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white !important;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(59,130,246,0.4);
    }

    /* Tables */
    .stDataFrame { border-radius: 10px; overflow: hidden; }

    /* Alerts */
    .stAlert { border-radius: 10px; }

    /* Headings */
    h1 { color: #f8fafc !important; font-weight: 700; }
    h2, h3 { color: #e2e8f0 !important; font-weight: 600; }

    /* Divider */
    hr { border-color: #334155; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Hero Section ──────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="
        background: linear-gradient(135deg, #1e3a5f 0%, #0f172a 50%, #1a1a2e 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 2.5rem 2rem;
        margin-bottom: 2rem;
        text-align: center;
    ">
        <h1 style="font-size:2.6rem; margin:0; color:#f8fafc;">
            🚗 Car Showroom Manager
        </h1>
        <p style="color:#94a3b8; font-size:1.1rem; margin-top:0.5rem;">
            Professional Installment &amp; Customer Management System
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Quick-nav cards (clickable) ───────────────────────────────────────────────
stats = get_stats()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div style="background:linear-gradient(135deg,#1e40af,#1e3a8a);
                    border-radius:12px;padding:1.5rem;text-align:center;
                    border:1px solid #3b82f6;">
            <div style="font-size:2.5rem">📊</div>
            <h3 style="color:#93c5fd;margin:0.5rem 0 0.3rem">Dashboard</h3>
            <p style="color:#bfdbfe;font-size:0.85rem;margin:0">
                View stats, revenue &amp; recent activity
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/dashboard.py", label="Open Dashboard →", icon="📊", use_container_width=True)

with col2:
    st.markdown(
        """
        <div style="background:linear-gradient(135deg,#065f46,#064e3b);
                    border-radius:12px;padding:1.5rem;text-align:center;
                    border:1px solid #10b981;">
            <div style="font-size:2.5rem">👥</div>
            <h3 style="color:#6ee7b7;margin:0.5rem 0 0.3rem">Customers</h3>
            <p style="color:#a7f3d0;font-size:0.85rem;margin:0">
                Add, view &amp; manage customer records
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/customers.py", label="Manage Customers →", icon="👥", use_container_width=True)

with col3:
    st.markdown(
        """
        <div style="background:linear-gradient(135deg,#7c2d12,#431407);
                    border-radius:12px;padding:1.5rem;text-align:center;
                    border:1px solid #f97316;">
            <div style="font-size:2.5rem">💳</div>
            <h3 style="color:#fdba74;margin:0.5rem 0 0.3rem">Payments</h3>
            <p style="color:#fed7aa;font-size:0.85rem;margin:0">
                Track installments &amp; send reminders
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/payments.py", label="View Payments →", icon="💳", use_container_width=True)

st.markdown("---")

# ── Live snapshot ─────────────────────────────────────────────────────────────
st.subheader("Live Overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Customers", stats["total_customers"])
m2.metric("Revenue Collected", f"Rs {stats['total_revenue']:,.0f}")
m3.metric("Pending", f"Rs {stats['pending_amount']:,.0f}")
m4.metric("Overdue", stats["overdue_count"])

st.markdown(
    "<p style='text-align:center;color:#475569;margin-top:1.5rem;font-size:0.85rem;'>"
    "Use the buttons above or the sidebar ← to navigate."
    "</p>",
    unsafe_allow_html=True,
)

# ── Sidebar branding ──────────────────────────────────────────────────────────
st.sidebar.markdown(
    """
    <div style="text-align:center;padding:1rem 0 0.5rem;">
        <div style="font-size:2rem">🚗</div>
        <div style="font-weight:700;font-size:1.1rem;color:#f8fafc;">
            Car Showroom
        </div>
        <div style="font-size:0.75rem;color:#64748b;">Management System</div>
    </div>
    <hr style="border-color:#334155;margin:0.5rem 0 1rem;">
    """,
    unsafe_allow_html=True,
)
st.sidebar.success("✅ System Ready — Database Connected")