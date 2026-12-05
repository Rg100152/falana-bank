import pytest
from services.customer_service import create_customer
from services.account_service import open_account
from services.transaction_service import deposit, withdraw, transfer
from database.connection import get_session


def _setup_two_accounts(session, user):
    c1 = create_customer(session, user, "A", "One")
    c2 = create_customer(session, user, "B", "Two")
    a1 = open_account(session, user, c1.id, "checking", "USD", 10000)
    a2 = open_account(session, user, c2.id, "checking", "USD", 5000)
    return a1, a2


def test_deposit(admin_user):
    with get_session() as session:
        c = create_customer(session, admin_user, "X", "Y")
        acc = open_account(session, admin_user, c.id, "checking", "USD", 0)
        txn = deposit(session, admin_user, acc.id, 2500)
        assert txn.reference.startswith("TXN-")
        assert acc.balance == 2500


def test_withdraw_insufficient(admin_user):
    with get_session() as session:
        c = create_customer(session, admin_user, "X", "Y")
        acc = open_account(session, admin_user, c.id, "checking", "USD", 1000)
        with pytest.raises(ValueError):
            withdraw(session, admin_user, acc.id, 2000)


def test_transfer_atomic(admin_user):
    with get_session() as session:
        a1, a2 = _setup_two_accounts(session, admin_user)
        b1_before = a1.balance
        b2_before = a2.balance
        amt = 3000
        transfer(session, admin_user, a1.id, a2.id, amt)
        session.refresh(a1); session.refresh(a2)
        assert a1.balance == b1_before - amt
        assert a2.balance == b2_before + amt


def test_transfer_insufficient_rollback(admin_user):
    with get_session() as session:
        a1, a2 = _setup_two_accounts(session, admin_user)
        b1_before = a1.balance
        b2_before = a2.balance
        with pytest.raises(ValueError):
            transfer(session, admin_user, a1.id, a2.id, 999999)
        session.refresh(a1); session.refresh(a2)
        assert a1.balance == b1_before
        assert a2.balance == b2_before


def test_transfer_same_account(admin_user):
    with get_session() as session:
        a1, _ = _setup_two_accounts(session, admin_user)
        with pytest.raises(ValueError):
            transfer(session, admin_user, a1.id, a1.id, 100)
