from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.orm import Session as DBSession
from auth.session.session_model import UserSession
from auth.session.session_store import SessionStore
from auth.session.session_store_provider import get_session_store
from auth.user.user_roles import UserRole
from auth.user.user_service import UserService
from auth.user.user_service_provider import get_user_service
from database import get_db
from typing import Callable, Protocol, TypeVar
import schema

SESSION_COOKIE_NAME = "user_session"

def get_current_user(
    user_session_id: str | None = Cookie(None, alias=SESSION_COOKIE_NAME),
    session_store: SessionStore = Depends(get_session_store),
    user_service: UserService = Depends(get_user_service),
    db: DBSession = Depends(get_db),
) -> schema.User:
    """
    Retrieves the current authenticated user based on session cookie.
    Raises 401 if session or user is invalid.
    """
    if not user_session_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    user_session: UserSession | None = session_store.get(user_session_id)
    if not user_session:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    user_model = user_service.get_by_id(user_session.user_id, db)
    if not user_model:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # Convert SQLAlchemy model to schema.User
    return schema.User.model_validate(user_model)


def require_role(role: UserRole):
    def dependency(current_user: schema.User = Depends(get_current_user)) -> schema.User:
        
        user_role = current_user.role
        if user_role < role:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return dependency




class OwnedResource(Protocol):
    user_id: int

T = TypeVar("T", bound=OwnedResource)

def require_owner_or_role(
    *,
    required_role: UserRole,
    get_resource: Callable[...,T],
):
    def dependency(
        current_user: schema.User = Depends(get_current_user),
        resource: OwnedResource = Depends(get_resource),
    ):
        if resource.user_id == current_user.id:
            return resource

        if current_user.role >= required_role:
            return resource

        raise HTTPException(
            status_code=403,
            detail="Not authorized to modify this resource",
        )

    return dependency
