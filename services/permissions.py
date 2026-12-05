"""Role-based permission helpers."""
from models.user import User

PERMISSIONS = {
    "Administrator": {
        "manage_staff", "view_audit", "manage_settings", "manage_customers",
        "manage_accounts", "transactions", "view_reports", "export_reports",
    },
    "Manager": {
        "manage_customers", "manage_accounts", "view_reports", "export_reports",
        "transactions", "view_audit",
    },
    "Teller": {
        "manage_customers", "manage_accounts", "transactions",
    },
}


def has_permission(user: User | None, perm: str) -> bool:
    if user is None or not user.is_active or user.is_locked:
        return False
    return perm in PERMISSIONS.get(user.role, set())
