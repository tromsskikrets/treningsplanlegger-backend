from fastapi import Depends, HTTPException
from auth.user.user_provider import get_current_user
from auth.user.user_roles import UserRole
from crud.activity import fetch_activity_body, fetch_activity_by_id
from database import get_db
from sqlalchemy.orm import Session

from models.activity import Activity, ActivityBody
import schema

def get_activity_body(activity_id: int, language_id: int, db: Session = Depends(get_db)) -> ActivityBody:
    """
    Fetch activity body by activity id and language_id from db

    Raises HTTPExeption 404 not found if no activity body is found
    """
    activity_body = fetch_activity_body(db, activity_id, language_id)
    if activity_body is None:
        raise HTTPException(404, "No activity body found")
    return activity_body

def get_activity_by_id(activity_id: int, db: Session = Depends(get_db)) -> Activity:
    """
    Fetch activity by activity id from db

    Raises HTTPExeption 404 not found if no activity is found
    """
    activity = fetch_activity_by_id(activity_id, db)
    if activity is None:
        raise HTTPException(404, "Acitivity id not found")
    return activity

def require_activity_or_body_owner_or_role(
    *,
    required_role: UserRole,
):
    def dependency(
        current_user: schema.User = Depends(get_current_user),
        activity_body: ActivityBody = Depends(get_activity_body),
    ) -> ActivityBody:
        # Body owner
        if activity_body.user_id == current_user.id:
            return activity_body

        # Activity owner
        if activity_body.activity.user_id == current_user.id:
            return activity_body

        # Role-based override
        if current_user.role >= required_role:
            return activity_body

        raise HTTPException(
            status_code=403,
            detail="Not authorized to modify this activity body",
        )

    return dependency