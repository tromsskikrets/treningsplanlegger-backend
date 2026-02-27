from fastapi import Depends, HTTPException
from crud import activity
from crud.misc import fetch_language
from sqlalchemy.orm import Session

from database import get_db
from dependencies.activity import get_activity_by_id
from models.activity import Activity, ActivityBody


def get_language(language_id: int, db: Session = Depends(get_db)):
    try:
        return fetch_language(db,language_id)
    except ValueError:
        raise HTTPException(404, "Language id not found")
    
def require_activity_language_not_exists(language_id: int, target_activity: Activity = Depends(get_activity_by_id), db: Session = Depends(get_db)):
    activity_body = db.query(ActivityBody).filter(
        ActivityBody.activity_id == target_activity.id,
        ActivityBody.language_id == language_id).first()
    if activity_body is not None:
        raise HTTPException(409, f"Language id {language_id} allready exists for activity with id {target_activity.id}")