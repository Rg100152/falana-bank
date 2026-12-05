<div align="center">

# 🏦 Falana Bank

### Desktop Banking Management Prototype

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-Qt%206-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://www.qt.io/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/Rg100152/falana-bank?style=for-the-badge)](https://github.com/Rg100152/falana-bank/stargazers)

<br/>

<img src="assets/logo.jpg" alt="Falana Bank Logo" width="120" />

<br/>

> A modern desktop banking-management prototype for learning and demonstration.  
> **Not for production banking use.**

<img src="assets/banner.jpg" alt="Falana Bank Banner" width="100%" />

</div>

---

## 📑 Table of Contents

- [✨ Features](#-features)
- [📸 Screenshots](#-screenshots)
- [🛠 Tech Stack](#-tech-stack)
- [📂 Project Structure](#-project-structure)
- [🚀 Getting Started](#-getting-started)
- [🔑 Demo Credentials](#-demo-credentials)
- [🧪 Running Tests](#-running-tests)
- [🔒 Security Notes](#-security-notes)
- [🤝 Contributing](#-contributing)
- [📜 License](#-license)

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🔐 Authentication & Roles
- Administrator, Manager, Teller roles
- bcrypt password hashing (never plain text)
- Active / locked / disabled states
- Role checks enforced in the service layer

</td>
<td width="50%">

### 👤 Customer Management
- Create, search, edit, deactivate
- Auto-generated customer numbers
- Contact details & address
- Linked accounts & history

</td>
</tr>
<tr>
<td width="50%">

### 💳 Account Management
- Open, freeze, unfreeze, close
- Unique account numbers
- Checking / Savings / Business types
- Closing checks for non-zero balances

</td>
<td width="50%">

### 💸 Transactions
- Deposits, withdrawals, transfers
- **Atomic transfers** (both or neither)
- Unique reference + timestamp
- History filters by account, type, status

</td>
</tr>
<tr>
<td width="50%">

### 📊 Reports & Export
- Transaction totals by date range
- Account & customer summaries
- CSV export with permission checks

</td>
<td width="50%">

### 🧾 Audit & Admin
- Audit log for sensitive actions
- Staff management (admin only)
- Role assignment & lock/unlock
- Database backup controls

</td>
</tr>
</table>

---

## 📸 Screenshots

<div align="center">

| 🔑 Login | 📊 Dashboard |
|---|---|
| <img src="assets/screenshots/login.png" alt="Login Screen" width="420" /> | <img src="assets/screenshots/dashboard.png" alt="Dashboard" width="420" /> |

</div>

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12+ |
| UI | PySide6 (Qt 6) |
| Database | SQLite |
| ORM | SQLAlchemy 2.x |
| Password Hashing | bcrypt |
| Testing | pytest |

---

## 📂 Project Structure

```text
falana_bank/
├── app.py
├── config.py
├── requirements.txt
├── assets/
│   ├── logo.jpg
│   ├── banner.jpg
│   └── screenshots/
├── database/
├── models/
├── services/
├── ui/
└── tests/
```

---

## 🚀 Getting Started

### 1️⃣ Clone the repository

```bash
git clone https://github.com/Rg100152/falana-bank.git
cd falana-bank
```

### 2️⃣ Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run the app

```bash
python3 app.py
```

---

## 🔑 Demo Credentials

| Username | Password | Role |
|---|---|---|
| `admin` | `Admin123!` | Administrator |
| `teller` | `Teller123!` | Teller |
| `manager` | `Manager123!` | Manager |

---

## 🧪 Running Tests

```bash
pytest -q
```

---

## 🔒 Security Notes

- 🔑 Passwords stored as **bcrypt hashes** — never plain text.
- 🛡️ Role permissions enforced in the **service layer**, not just the UI.
- 💾 All balance-changing operations use **database transactions**.
- 💰 Money stored as **integer minor units (cents)** — no floats.
- 🧪 Use **fictional records only** in this prototype.

---

## 🤝 Contributing

Contributions are welcome! 🎉

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m "Add amazing feature"`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📜 License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for more information.

---

<div align="center">

**Built with ❤️ as a learning project.**

⭐ If you found this useful, consider giving it a star!

</div>
