"""Audit logging service."""
from sqlalchemy.orm import Session

from models.audit_log import AuditLog


def log_action(session: Session, user_id: int | None, action: str,
               record_type: str | None = None, record_id: int | None = None,
               details: str | None = None) -> AuditLog:
    entry = AuditLog(
        user_id=user_id, action=action, record_type=record_type,
        record_id=record_id, details=details,
    )
    session.add(entry)
    session.flush()
    return entry
