from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User
from app.schemas import UserResponse, UserCreate
from app.dependencies import any_authenticated, admin_required, get_current_user
from app.utils.hashing import get_password_hash

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(any_authenticated)):
    """Get current authenticated user's information"""
    return current_user

@router.get("/", response_model=List[UserResponse])
def get_all_users(
    current_user: User = Depends(admin_required),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all users (Admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@router.get("/{user_id}", response_model=UserResponse)
def get_user_by_id(
    user_id: int,
    current_user: User = Depends(any_authenticated),
    db: Session = Depends(get_db)
):
    """Get user by ID (admins can get any, users can only get themselves)"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if current user is admin or requesting their own info
    if current_user.role.value != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return user

@router.put("/{user_id}/role")
def update_user_role(
    user_id: int,
    new_role: str,
    current_user: User = Depends(admin_required),
    db: Session = Depends(get_db)
):
    """Update user role (Admin only)"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    from app.models import UserRole
    try:
        user.role = UserRole(new_role)
        db.commit()
        return {"message": f"User role updated to {new_role}"}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid role")