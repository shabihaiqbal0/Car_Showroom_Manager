# 🚗 Car Showroom Manager

A professional **Installment Management System** built with Python and Streamlit.
Manage customers, car installments, and payment reminders — all stored locally via SQLite.

---

## 📁 Project Structure

```
Car_Showroom_Manager/
├── app.py              ← Main entry point (Home page)
├── database.py         ← All SQLite queries & helpers
├── models.py           ← Dataclass models
├── requirements.txt
├── .env
└── pages/
    ├── dashboard.py    ← KPI stats, charts, overdue alerts
    ├── customers.py    ← Add / view / delete customers
    └── payments.py     ← Track & mark installment payments
```

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

The app will open at **http://localhost:8501** in your browser.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📊 Dashboard | Live KPIs, revenue chart, overdue summary |
| 👥 Customers | Add customers with full installment schedule |
| 💳 Payments | Overdue / upcoming / all payments with filters |
| ✅ Mark Paid | One-click payment confirmation |
| 🗑️ Delete | Remove customers and their payment history |
| 🔍 Search | Filter customers and payments by name/car |

---

## 🛠 Tech Stack

- **Frontend**: Streamlit (multi-page)
- **Database**: SQLite (local, no setup required)
- **Language**: Python 3.10+

---

## 📌 Notes

- The database file (`showroom.db`) is created automatically on first run.
- No external APIs or cloud services required.
- `.env` file is present for future API key usage.
