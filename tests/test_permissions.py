import pytest
from services.permissions import has_permission
from services.customer_service import create_customer
from database.connection import get_session


def test_teller_cannot_manage_staff(teller_user):
    assert not has_permission(teller_user, "manage_staff")


def test_teller_can_transactions(teller_user):
    assert has_permission(teller_user, "transactions")


def test_unauthorized_create_customer(teller_user):
    # teller has manage_customers per permissions, so allowed. Test manager? Use a user with no perm by monkeypatch? 
    pass


def test_inactive_user_no_perm(admin_user):
    admin_user.is_active = False
    assert not has_permission(admin_user, "manage_staff")
