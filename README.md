# 🏠 NIVAAS — PG Mediator Platform
### Python Flask Web App (converted from Tkinter)

---

## 🚀 How to Run

### Step 1 — Install Python
Download from https://python.org (version 3.8 or higher)

### Step 2 — Install dependencies
Open terminal/cmd in the `nivaas` folder and run:
```
pip install -r requirements.txt
```

### Step 3 — Start the app
```
python app.py
```

### Step 4 — Open in browser
Go to: **http://127.0.0.1:5000**

The database (`nivaas.db`) is created automatically with all 4 sample PGs.

---

## 🔑 Login Credentials

| Role    | Username | Password   |
|---------|----------|------------|
| Admin   | admin    | admin123   |
| Owner   | owner    | owner123   |
| Student | student  | student123 |

---

## ✨ Features

### Student
- Browse all approved PG listings
- Search by name, area, amenities
- Filter by gender (Boys / Girls / Both)
- Filter by area
- View full PG detail page

### Owner
- Submit new PG listings (goes to admin for approval)
- Edit existing listings
- View status: Pending / Approved / Rejected

### Admin
- View dashboard with stats
- Approve or Reject pending PGs
- Re-approve rejected PGs
- Delete listings
- View all registered users

---

## 📋 All 4 PG Listings (from original tkinter code)

1. **Bliss Homes 3** — Ambawadi, Ahmedabad ⭐⭐⭐⭐⭐
2. **M Living PG (Kabaria Group)** — Ambawadi, Ahmedabad ⭐⭐⭐⭐
3. **Nupur Paying Guest / Hostels** — Motera, Ahmedabad ⭐⭐⭐
4. **Home Style Girls PG** — Navrangpura, Ahmedabad ⭐⭐⭐⭐

---

## 📁 Project Structure
```
nivaas/
├── app.py               ← Main Flask app + all routes + database
├── requirements.txt     ← pip dependencies
├── README.md
├── instance/
│   └── nivaas.db        ← SQLite database (auto-created on first run)
├── templates/
│   ├── base.html        ← Navigation, footer, flash messages
│   ├── login.html
│   ├── register.html
│   ├── listings.html    ← Student panel (all PG fields from tkinter)
│   ├── pg_detail.html   ← Full PG info page
│   ├── owner_panel.html ← Owner dashboard
│   ├── submit_pg.html   ← Add / Edit PG form
│   └── admin_panel.html ← Admin dashboard + approval panel
└── static/
    └── css/
        └── style.css
```
