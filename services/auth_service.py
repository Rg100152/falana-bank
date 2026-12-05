"""Authentication and user management service."""
import bcrypt
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import User

ROLES = ["Administrator", "Manager", "Teller"]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def authenticate(session: Session, username: str, password: str) -> User | None:
    user = session.execute(
        select(User).where(User.username == username)
    ).scalar_one_or_none()
    if user is None:
        return None
    if not user.is_active or user.is_locked:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_user(session: Session, username: str, password: str, role: str) -> User:
    if role not in ROLES:
        raise ValueError("Invalid role")
    if session.execute(select(User).where(User.username == username)).scalar_one_or_none():
        raise ValueError("Username already exists")
    user = User(username=username, password_hash=hash_password(password), role=role)
    session.add(user)
    session.flush()
    return user


def change_password(session: Session, user_id: int, new_password: str) -> None:
    user = session.get(User, user_id)
    if user is None:
        raise ValueError("User not found")
    user.password_hash = hash_password(new_password)


def set_active(session: Session, user_id: int, active: bool) -> None:
    user = session.get(User, user_id)
    if user is None:
        raise ValueError("User not found")
    user.is_active = active


def set_locked(session: Session, user_id: int, locked: bool) -> None:
    user = session.get(User, user_id)
    if user is None:
        raise ValueError("User not found")
    user.is_locked = locked


def set_role(session: Session, user_id: int, role: str) -> None:
    if role not in ROLES:
        raise ValueError("Invalid role")
    user = session.get(User, user_id)
    if user is None:
        raise ValueError("User not found")
    user.role = role
