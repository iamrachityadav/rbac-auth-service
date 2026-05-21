from fastapi import APIRouter, Depends, HTTP_status
from app.dependencies import admin_required
from app.models import User

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/dashboard")
def admin_dashboard(current_user: User = Depends(admin_required)):
    """Admin-only dashboard endpoint"""
    return {
        "message": "Welcome to Admin Dashboard",
        "admin_info": {
            "id": current_user.id,
            "username": current_user.username,
            "role": current_user.role.value
        },
        "features": [
            "User management",
            "System configuration",
            "Analytics access",
            "Role management"
        ]
    }

@router.get("/system-stats")
def system_stats(current_user: User = Depends(admin_required)):
    """Get system statistics (Admin only)"""
    # In production, this would query actual system stats
    return {
        "total_users": "query from DB",
        "active_sessions": "count active tokens",
        "api_requests_today": "track with middleware",
        "system_health": "operational"
    }