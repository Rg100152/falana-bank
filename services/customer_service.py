"""Customer management service."""
import re
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from models.customer import Customer
from services.audit_service import log_action
from services.permissions import has_permission


def _next_customer_number(session: Session) -> str:
    count = session.query(Customer).count()
    return f"CUST-{count + 1:06d}"


def create_customer(session: Session, user, first_name: str, last_name: str,
                    email=None, phone=None, address=None) -> Customer:
    if not has_permission(user, "manage_customers"):
        raise PermissionError("Not permitted")
    if not first_name or not last_name:
        raise ValueError("First and last name required")
    if email and not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        raise ValueError("Invalid email")
    cust = Customer(
        customer_number=_next_customer_number(session),
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        email=email.strip() if email else None,
        phone=phone.strip() if phone else None,
        address=address.strip() if address else None,
        status="active",
    )
    session.add(cust)
    session.flush()
    log_action(session, user.id, "create_customer", "customer", cust.id,
               f"Created customer {cust.customer_number}")
    return cust


def update_customer(session: Session, user, customer_id: int, **fields) -> Customer:
    if not has_permission(user, "manage_customers"):
        raise PermissionError("Not permitted")
    cust = session.get(Customer, customer_id)
    if cust is None:
        raise ValueError("Customer not found")
    for k, v in fields.items():
        if hasattr(cust, k) and v is not None:
            setattr(cust, k, v)
    session.flush()
    log_action(session, user.id, "update_customer", "customer", cust.id, "Updated customer")
    return cust


def deactivate_customer(session: Session, user, customer_id: int) -> Customer:
    if not has_permission(user, "manage_customers"):
        raise PermissionError("Not permitted")
    cust = session.get(Customer, customer_id)
    if cust is None:
        raise ValueError("Customer not found")
    cust.status = "inactive"
    session.flush()
    log_action(session, user.id, "deactivate_customer", "customer", cust.id, "Deactivated customer")
    return cust


def get_customer(session: Session, customer_id: int) -> Customer | None:
    return session.get(Customer, customer_id)


def search_customers(session: Session, query: str = "") -> list[Customer]:
    q = query.strip()
    stmt = select(Customer)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(
            Customer.first_name.ilike(like),
            Customer.last_name.ilike(like),
            Customer.customer_number.ilike(like),
            Customer.email.ilike(like),
            Customer.phone.ilike(like),
        ))
    return list(session.execute(stmt.order_by(Customer.id.desc())).scalars().all())
