from typing import Sequence
from fastapi import APIRouter, Depends, HTTPException, Path, Body
from sqlalchemy.orm import Session

from auth.user.user_provider import require_role
from auth.user.user_roles import UserRole
from auth.user.user_service import UserService
from auth.user.user_service_provider import get_user_service
from database import get_db
from models.user import User
import schema

router = APIRouter(tags=["User"])

@router.delete("/{user_id}", summary="Delete a user")
def delete_user(
    user_id: int = Path(..., description="ID of the user to delete"),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    user_service: UserService =  Depends(get_user_service),
    db: Session = Depends(get_db),
):
    """
    -------------------------------
    Delete a user (admin-only)
    -------------------------------
    """
    # Prevent self-deletion
    if current_user.id == user_id:
        raise HTTPException(400, "You cannot delete your own account")

    target_user = user_service.get_by_id(user_id, db)
    if not target_user:
        raise HTTPException(404, "User not found")

    # prevent deleting users with higher roles
    if target_user.role > current_user.role:
        raise HTTPException(403, "Cannot delete a user with higher role")

    deleted_user = user_service.delete_user(user_id=user_id, db=db)

    return {"status": "deleted", "user_id": deleted_user.id}



@router.put("/{user_id}/role", summary="Update a user's role")
def update_user_role(
    user_id: int = Path(..., description="ID of the user to update"),
    new_role: UserRole = Body(..., description="New role for the user"),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    user_service: UserService =  Depends(get_user_service),
    db: Session = Depends(get_db),
):
    """
    -------------------------------
    Update a user's role (admin-only)
    -------------------------------
    """
    # Prevent self-role changes
    if current_user.id == user_id:
        raise HTTPException(400, "You cannot change your own role")

    target_user = user_service.get_by_id(user_id, db)
    if not target_user:
        raise HTTPException(404, "User not found")

    if target_user.role > current_user.role:
        raise HTTPException(403, "Cannot change role of user with higher role than your own")
    
    if new_role > current_user.role:
        raise HTTPException(403, "Cannot assign role higher than your own")
    

    # Update role via service
    updated_user = user_service.update_role(user_id=user_id, new_role=new_role, db=db)
    db.refresh(updated_user)
    return {"user_id": updated_user.id, "new_role": updated_user.role}

@router.get("/",summary="Get a list of all users",
            dependencies=[
                Depends(require_role(UserRole.ADMIN))
            ])
def get_all_users(
    user_service: UserService = Depends(get_user_service),
    db: Session = Depends(get_db)
) -> Sequence[schema.User]:
    """
    -------------------------------
    Get a list of all registered users (admin-only)
    -------------------------------
    """
    return user_service.get_all_users(db)
