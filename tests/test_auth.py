from database.connection import get_session
from services.auth_service import authenticate, hash_password, verify_password


def test_password_hash():
    h = hash_password("secret")
    assert h != "secret"
    assert verify_password("secret", h)
    assert not verify_password("wrong", h)


def test_authenticate_success(admin_user):
    with get_session() as session:
        u = authenticate(session, "admin", "Admin123!")
        assert u is not None
        assert u.role == "Administrator"


def test_authenticate_fail():
    with get_session() as session:
        assert authenticate(session, "admin", "wrong") is None
        assert authenticate(session, "nope", "x") is None
