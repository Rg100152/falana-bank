# Falana Bank — Desktop Banking Management Prototype

![Banner](assets/banner.jpg)

**Falana Bank** is a desktop banking-management prototype built with **Python**, **PySide6**, and **SQLite**. It demonstrates staff login, customer/account management, deposits, withdrawals, atomic transfers, transaction history, reports, audit logging, and role-based permissions.

> ⚠️ **Prototype disclaimer:** This is a learning/demo application. It is **not** suitable for handling real customers' money or sensitive banking data without professional security, compliance, infrastructure, and operational review.

## Screenshots

| Login | Dashboard |
|---|---|
| ![Login](assets/screenshots/login.png) | ![Dashboard](assets/screenshots/dashboard.png) |

## Features

- **Authentication & roles:** Administrator, Manager, Teller; bcrypt password hashing; active/locked states.
- **Customer management:** create, search, edit, deactivate.
- **Accounts:** open, freeze/unfreeze, close (with balance checks); unique account numbers.
- **Transactions:** deposits, withdrawals, transfers; atomic transfer (both or neither); unique references; history filters.
- **Reports:** transaction totals, account/customer summaries; CSV export with permission checks.
- **Audit log:** records who performed each important action and when.
- **Staff management:** admin-only user creation, role assignment, lock/unlock.
- **Settings:** database backup.

## Tech Stack

- Python 3.12+
- PySide6 (Qt) for the desktop UI
- SQLAlchemy 2.x + SQLite
- bcrypt for password hashing
- pytest for tests

## Project Structure

```text
falana_bank/
├── app.py
├── config.py
├── requirements.txt
├── assets/
├── database/
├── models/
├── services/
├── ui/
└── tests/
```

## Getting Started

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Or install system-wide:

```bash
pip install --break-system-packages -r requirements.txt
```

### 2. Run the app

```bash
python3 app.py
```

### Demo credentials

| Username | Password | Role |
|---|---|---|
| admin | Admin123! | Administrator |
| teller | Teller123! | Teller |
| manager | Manager123! | Manager |

## Running Tests

```bash
pytest -q
```

## Security Notes

- Passwords are stored as bcrypt hashes, never plain text.
- Role permissions are enforced in the service layer, not only in the UI.
- All balance-changing operations use database transactions.
- Money is stored as integer minor units (cents), not floats.
- Use fictional records only.

## License

MIT License — see [LICENSE](LICENSE).

## Contributing

Contributions are welcome. Please open an issue or pull request.

---

Built as a learning project. Not for production banking use.
