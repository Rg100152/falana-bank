from services.customer_service import create_customer
from services.account_service import open_account, update_status
from database.connection import get_session


def test_open_account(admin_user):
    with get_session() as session:
        cust = create_customer(session, admin_user, "John", "Doe")
        acc = open_account(session, admin_user, cust.id, "checking", "USD", 1000)
        assert acc.account_number.startswith("ACC-")
        assert acc.balance == 1000
        assert acc.status == "active"


def test_close_requires_zero_balance(admin_user):
    with get_session() as session:
        cust = create_customer(session, admin_user, "Jane", "Doe")
        acc = open_account(session, admin_user, cust.id, "checking", "USD", 500)
        import pytest
        with pytest.raises(ValueError):
            update_status(session, admin_user, acc.id, "closed")
        # withdraw all then close
        from services.transaction_service import withdraw
        withdraw(session, admin_user, acc.id, 500)
        update_status(session, admin_user, acc.id, "closed")
        assert session.get(type(acc), acc.id).status == "closed"
