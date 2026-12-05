"""Account management service."""
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.account import Account
from models.customer import Customer
from services.audit_service import log_action
from services.permissions import has_permission

ACCOUNT_TYPES = ["checking", "savings", "business"]
ACCOUNT_STATUSES = ["pending", "active", "frozen", "closed"]


def _next_account_number(session: Session) -> str:
    count = session.query(Account).count()
    return f"ACC-{count + 1:08d}"


def open_account(session: Session, user, customer_id: int, account_type: str = "checking",
                 currency: str = "USD", initial_balance: int = 0) -> Account:
    if not has_permission(user, "manage_accounts"):
        raise PermissionError("Not permitted")
    cust = session.get(Customer, customer_id)
    if cust is None or cust.status != "active":
        raise ValueError("Customer must be active")
    if account_type not in ACCOUNT_TYPES:
        raise ValueError("Invalid account type")
    if initial_balance < 0:
        raise ValueError("Initial balance cannot be negative")
    acc = Account(
        account_number=_next_account_number(session),
        customer_id=customer_id,
        account_type=account_type,
        currency=currency,
        balance=initial_balance,
        status="active",
    )
    session.add(acc)
    session.flush()
    log_action(session, user.id, "open_account", "account", acc.id,
               f"Opened {account_type} account {acc.account_number}")
    return acc


def get_account(session: Session, account_id: int) -> Account | None:
    return session.get(Account, account_id)


def get_account_by_number(session: Session, number: str) -> Account | None:
    return session.execute(
        select(Account).where(Account.account_number == number)
    ).scalar_one_or_none()


def update_status(session: Session, user, account_id: int, status: str) -> Account:
    if not has_permission(user, "manage_accounts"):
        raise PermissionError("Not permitted")
    if status not in ACCOUNT_STATUSES:
        raise ValueError("Invalid status")
    acc = session.get(Account, account_id)
    if acc is None:
        raise ValueError("Account not found")
    if status == "closed":
        if acc.balance != 0:
            raise ValueError("Cannot close account with non-zero balance")
        acc.closed_at = datetime.utcnow()
    acc.status = status
    session.flush()
    log_action(session, user.id, "update_account_status", "account", acc.id,
               f"Set status to {status}")
    return acc


def freeze(session, user, account_id):
    return update_status(session, user, account_id, "frozen")


def unfreeze(session, user, account_id):
    return update_status(session, user, account_id, "active")


def close_account(session, user, account_id):
    return update_status(session, user, account_id, "closed")


def search_accounts(session: Session, query: str = "", status: str | None = None) -> list[Account]:
    stmt = select(Account)
    q = query.strip()
    if q:
        like = f"%{q}%"
        stmt = stmt.where(Account.account_number.ilike(like))
    if status:
        stmt = stmt.where(Account.status == status)
    return list(session.execute(stmt.order_by(Account.id.desc())).scalars().all())
