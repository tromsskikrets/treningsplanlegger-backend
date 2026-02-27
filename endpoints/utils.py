from typing import Optional
from fastapi import HTTPException
import models
from sqlalchemy.orm import Session
import schema
from crud.activity import fetch_activity_body
from crud.session import get_section_body, get_session_body

def create_activity_response(db: Session, activity: models.Activity, language_id: int, activity_body: Optional[models.ActivityBody] = None) -> schema.Activity:
    if activity_body is None:
        activity_body = fetch_activity_body(db=db, activity_id=activity.id, language_id=language_id)
        if activity_body is None:
            raise HTTPException(status_code=404, detail="Activity body with specified language not found")
    
    return schema.Activity(
        id=activity.id,
        user_id=activity.user_id,
        body_user_id=activity_body.user_id,
        last_edited=activity.last_edited,
        original_language_id=activity.original_language_id,
        videoUrl=activity.videoUrl,
        branches=activity.branches,
        environments=activity.environments,
        skill_levels=activity.skill_levels,
        categories=activity.categories,
        focus_groups=activity.focus_groups,
        disabilities=activity.disabilities,
        equipment=activity.equipment,


        name=activity_body.name,
        description=activity_body.description,
        adaptations=activity_body.adaptations,
        tips=activity_body.tips,
    )

def create_section_response(db: Session, section: models.Section, language_id: int) -> schema.Section:
    section_body = get_section_body(db=db, section_id=section.id, language_id=language_id)
    if section_body is None:
        raise HTTPException(status_code=404, detail="Section body with specified language not found")
    
    activity_responses = []
    for activity in section.activities:
        try:
            activity_responses.append(
                create_activity_response(db, activity, language_id)
            )
        except HTTPException as e:
            if e.status_code != 404:
                raise e
            activity_responses.append(
                create_activity_response(db, activity, activity.original_language_id)
            )

    return schema.Section(
        id=section.id,
        title=section_body.title,
        activities=activity_responses
        )

def create_session_response(db: Session, session: models.Session, language_id: int) -> schema.Session:
    session_body = get_session_body(db=db, session_id=session.id, language_id=language_id)
    if session_body is None:
        raise HTTPException(status_code=404, detail="Session body with specified language not found")
    return schema.Session(
        id=session.id,
        user_id=session.user_id,
        last_edited=session.last_edited,
        original_language_id=session.original_language_id,
        branches=session.branches,
        categories=session.categories,

        sections=[create_section_response(db, section, language_id) for section in session.sections],

        title=session_body.title,
        description=session_body.description
    )