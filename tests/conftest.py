import os
import tempfile
from pathlib import Path

# set db path before importing app modules
_fd, _path = tempfile.mkstemp(suffix=".db")
os.close(_fd)
os.environ["FALANA_DB_PATH"] = _path

import pytest
from database.connection import init_db, engine, Base, SessionLocal
from services.auth_service import create_user


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def session():
    s = SessionLocal()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture
def admin_user(session):
    u = create_user(session, "admin", "Admin123!", "Administrator")
    session.commit()
    return u


@pytest.fixture
def teller_user(session):
    u = create_user(session, "teller", "Teller123!", "Teller")
    session.commit()
    return u
