# Car Showroom Manager

A professional **Installment Management System** built with Python and Streamlit.
Manage customers, car installments, and payment reminders — stored locally via SQLite.

---

## Project Structure

```
Car_Showroom_Manager/
├── app.py                 # Main entry point (Home page)
├── database.py            # SQLite queries, schema & migrations
├── models.py              # Dataclass models
├── requirements.txt
├── runtime.txt            # Python version for Streamlit Cloud
├── .streamlit/
│   ├── config.toml        # Theme & server settings
│   └── secrets.toml.example
└── pages/
    ├── dashboard.py     # KPI stats, charts, overdue alerts
    ├── customers.py     # Add / view / delete customers
    └── payments.py      # Track & mark installment payments
```

---

## Quick Start (Local)

```bash
# 1. Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

The SQLite database (`showroom.db`) is created automatically on first run. Existing databases are migrated in place when new columns are added.

---

## Sidebar Pages

| Page | Description |
|---|---|
| **Dashboard** | Live KPIs, revenue chart, overdue summary |
| **Customers** | Add customers with full installment schedule |
| **Payments** | Overdue / upcoming / all payments, mark paid |

---

## Tech Stack

- **Frontend**: Streamlit (multi-page)
- **Database**: SQLite (local file, no external setup)
- **Language**: Python 3.11+

---

## Deploy to Streamlit Cloud

1. Push this repository to GitHub (do **not** commit `.env`, `showroom.db`, or `.streamlit/secrets.toml`).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app** and select your repository.
4. Set **Main file path** to `app.py`.
5. Deploy.

**Notes for Cloud:**

- SQLite data is **ephemeral** on Streamlit Cloud (resets when the app sleeps or redeploys). For production, consider a hosted database (e.g. Supabase, PlanetScale).
- Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` locally if you add secrets later; on Cloud, use **Settings → Secrets**.

---

## Deploy to GitHub

```bash
git remote add origin https://github.com/shabihaiqbal0/Car_Showroom_Manager.git
git push -u origin main
```

Repository URL: **https://github.com/shabihaiqbal0/Car_Showroom_Manager**

### One-command deploy (after `gh auth login`)

```bash
gh repo create Car_Showroom_Manager --public --source=. --remote=origin --push --description "Car Showroom installment management app"
```

---

## Features

- Dashboard with KPIs and revenue chart
- Customer CRUD with auto-generated installment schedules
- Payment tracking: overdue, upcoming, filter, mark paid
- Search customers and payments by name, phone, or car
- Dark theme UI
