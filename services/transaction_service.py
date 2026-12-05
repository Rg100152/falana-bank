"""Transaction service."""
import uuid
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.account import Account
from models.transaction import Transaction
from services.audit_service import log_action
from services.permissions import has_permission


def _ref() -> str:
    return "TXN-" + uuid.uuid4().hex[:12].upper()


def _cents(amount) -> int:
    # amount may be float dollars or int cents; assume dollars input -> cents
    return int(round(float(amount) * 100))


def validate_amount(amount_cents: int):
    if not isinstance(amount_cents, int):
        raise ValueError("Amount must be integer cents")
    if amount_cents <= 0:
        raise ValueError("Enter an amount greater than zero.")


def deposit(session: Session, user, account_id: int, amount_cents: int,
           description: str | None = None) -> Transaction:
    if not has_permission(user, "transactions"):
        raise PermissionError("Not permitted")
    validate_amount(amount_cents)
    acc = session.get(Account, account_id)
    if acc is None:
        raise ValueError("Account not found")
    if acc.status != "active":
        raise ValueError("The account is inactive.")
    if acc.currency != "USD":
        pass
    acc.balance += amount_cents
    txn = Transaction(
        reference=_ref(),
        transaction_type="deposit",
        status="completed",
        amount=amount_cents,
        currency=acc.currency,
        from_account_id=None,
        to_account_id=acc.id,
        created_by_user_id=user.id,
        description=description,
    )
    session.add(txn)
    session.flush()
    log_action(session, user.id, "deposit", "transaction", txn.id,
               f"Deposit {amount_cents} to {acc.account_number}")
    return txn


def withdraw(session: Session, user, account_id: int, amount_cents: int,
            description: str | None = None) -> Transaction:
    if not has_permission(user, "transactions"):
        raise PermissionError("Not permitted")
    validate_amount(amount_cents)
    acc = session.get(Account, account_id)
    if acc is None:
        raise ValueError("Account not found")
    if acc.status != "active":
        raise ValueError("The account is inactive.")
    if acc.balance < amount_cents:
        raise ValueError("The withdrawal exceeds the available balance.")
    acc.balance -= amount_cents
    txn = Transaction(
        reference=_ref(),
        transaction_type="withdrawal",
        status="completed",
        amount=amount_cents,
        currency=acc.currency,
        from_account_id=acc.id,
        to_account_id=None,
        created_by_user_id=user.id,
        description=description,
    )
    session.add(txn)
    session.flush()
    log_action(session, user.id, "withdrawal", "transaction", txn.id,
               f"Withdrawal {amount_cents} from {acc.account_number}")
    return txn


def transfer(session: Session, user, from_account_id: int, to_account_id: int,
             amount_cents: int, description: str | None = None) -> Transaction:
    if not has_permission(user, "transactions"):
        raise PermissionError("Not permitted")
    validate_amount(amount_cents)
    if from_account_id == to_account_id:
        raise ValueError("The source and destination accounts must be different.")
    src = session.get(Account, from_account_id)
    dst = session.get(Account, to_account_id)
    if src is None or dst is None:
        raise ValueError("Account not found")
    if src.status != "active" or dst.status != "active":
        raise ValueError("Both accounts must be active.")
    if src.currency != dst.currency:
        raise ValueError("Currency mismatch between accounts.")
    if src.balance < amount_cents:
        raise ValueError("The transfer exceeds the available balance.")
    # atomic
    src.balance -= amount_cents
    dst.balance += amount_cents
    txn = Transaction(
        reference=_ref(),
        transaction_type="transfer",
        status="completed",
        amount=amount_cents,
        currency=src.currency,
        from_account_id=src.id,
        to_account_id=dst.id,
        created_by_user_id=user.id,
        description=description,
    )
    session.add(txn)
    session.flush()
    log_action(session, user.id, "transfer", "transaction", txn.id,
               f"Transfer {amount_cents} from {src.account_number} to {dst.account_number}")
    return txn


def list_transactions(session: Session, account_id: int | None = None,
                      txn_type: str | None = None, status: str | None = None,
                      limit: int = 500) -> list[Transaction]:
    stmt = select(Transaction)
    if account_id is not None:
        stmt = stmt.where(
            (Transaction.from_account_id == account_id) | (Transaction.to_account_id == account_id)
        )
    if txn_type:
        stmt = stmt.where(Transaction.transaction_type == txn_type)
    if status:
        stmt = stmt.where(Transaction.status == status)
    stmt = stmt.order_by(Transaction.created_at.desc()).limit(limit)
    return list(session.execute(stmt).scalars().all())


def reverse_transaction(session: Session, user, txn_id: int, reason: str) -> Transaction:
    if not has_permission(user, "transactions") and not has_permission(user, "manage_accounts"):
        raise PermissionError("Not permitted")
    # only managers/admins ideally
    if not (has_permission(user, "view_reports") or user.role == "Administrator"):
        raise PermissionError("Not permitted")
    orig = session.get(Transaction, txn_id)
    if orig is None:
        raise ValueError("Transaction not found")
    if orig.status != "completed":
        raise ValueError("Only completed transactions can be reversed")
    # apply reverse
    if orig.transaction_type == "deposit":
        acc = session.get(Account, orig.to_account_id)
        if acc.balance < orig.amount:
            raise ValueError("Insufficient balance to reverse")
        acc.balance -= orig.amount
    elif orig.transaction_type == "withdrawal":
        acc = session.get(Account, orig.from_account_id)
        acc.balance += orig.amount
    elif orig.transaction_type == "transfer":
        src = session.get(Account, orig.from_account_id)
        dst = session.get(Account, orig.to_account_id)
        if dst.balance < orig.amount:
            raise ValueError("Insufficient balance to reverse")
        dst.balance -= orig.amount
        src.balance += orig.amount
    orig.status = "reversed"
    rev = Transaction(
        reference=_ref(),
        transaction_type=orig.transaction_type,
        status="completed",
        amount=orig.amount,
        currency=orig.currency,
        from_account_id=orig.to_account_id,
        to_account_id=orig.from_account_id,
        created_by_user_id=user.id,
        description=f"Reversal of {orig.reference}: {reason}",
        reversed_transaction_id=orig.id,
    )
    # Actually for deposit reversal, direction swapped; mark as reversed txn
    session.add(rev)
    session.flush()
    log_action(session, user.id, "reverse_transaction", "transaction", orig.id, reason)
    return rev
