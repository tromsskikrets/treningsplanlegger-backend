from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from auth.user.user_provider import get_current_user
from auth.user.user_roles import UserRole
from crud import session
from database import get_db
import models
import schema

def get_session_by_id(session_id: int, db: Session = Depends(get_db)) -> models.Session:
    db_session = session.fetch_session(db=db, session_id=session_id)
    if db_session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return db_session

def get_section_by_id(section_id: int, db: Session = Depends(get_db)) -> models.Section:
    section = session.fetch_section(db, section_id)
    if section is None:
        raise HTTPException(status_code=404, detail="Section not found")
    return section

def require_session_owner_of_section_or_role(
    *,
    required_role: UserRole,
):
    def dependency(
        section: models.Section = Depends(get_section_by_id), 
        current_user: schema.User = Depends(get_current_user),
    ) -> models.Section:
        # Check section owner
        if section.session.user.id == current_user.id:
            return section

        # Role-based override
        if current_user.role >= required_role:
            return section

        raise HTTPException(
            status_code=403,
            detail="Not authorized to modify this activity body",
        )

    return dependency