"""Report service."""
from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models.transaction import Transaction
from models.account import Account
from models.customer import Customer


def transaction_totals(session: Session, start, end) -> dict:
    stmt = select(Transaction).where(Transaction.created_at >= start, Transaction.created_at <= end)
    txns = list(session.execute(stmt).scalars().all())
    deposits = sum(t.amount for t in txns if t.transaction_type == "deposit")
    withdrawals = sum(t.amount for t in txns if t.transaction_type == "withdrawal")
    transfers = sum(t.amount for t in txns if t.transaction_type == "transfer")
    return {
        "count": len(txns),
        "deposits": deposits,
        "withdrawals": withdrawals,
        "transfers": transfers,
        "total": deposits + withdrawals + transfers,
    }


def account_summary(session: Session) -> list[dict]:
    accounts = list(session.execute(select(Account)).scalars().all())
    out = []
    for a in accounts:
        cust = session.get(Customer, a.customer_id)
        out.append({
            "account_number": a.account_number,
            "customer": f"{cust.first_name} {cust.last_name}" if cust else "",
            "type": a.account_type,
            "status": a.status,
            "balance": a.balance,
            "currency": a.currency,
        })
    return out


def customer_summary(session: Session) -> list[dict]:
    customers = list(session.execute(select(Customer)).scalars().all())
    out = []
    for c in customers:
        accs = list(session.execute(select(Account).where(Account.customer_id == c.id)).scalars().all())
        out.append({
            "customer_number": c.customer_number,
            "name": f"{c.first_name} {c.last_name}",
            "status": c.status,
            "accounts": len(accs),
            "balance": sum(a.balance for a in accs),
        })
    return out
