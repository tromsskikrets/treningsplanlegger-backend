from typing import List, Optional
from sqlalchemy import distinct, func, or_
from sqlalchemy.orm import Session, aliased
from fastapi import HTTPException
from crud.activity import attach_named_entities
import models
from models.activity import Activity, ActivityBody
from models.image import Image
from models.misc import Branch, Disability, Language
from models.misc import Environment, FocusGroup, Category, SkillLevel
from models.session import Section, SectionBody, SessionBody
import schema
from schema.utils import SearchParamaters


def create_session(
    db: Session,
    session: schema.SessionCreate,
    user: schema.User,
    language: Language,
    activities: List[List[Activity]]
):
    db_session = models.Session(
        sections_count=session.sections,
        user_id=user.id,
        original_language=language
    )
    db.add(db_session)

    db_session_body = models.SessionBody(
        session=db_session,
        language=language,
        user_id=user.id,
        title=session.title,
        description=session.description,
    )
    db.add(db_session_body)

    attach_named_entities(
        db=db,
        names=session.branches,
        model=Branch,
        collection=db_session.branches,
    )
    attach_named_entities(
        db=db,
        names=session.categories,
        model=Category,
        collection=db_session.categories,
    )

    for section_index, section_title in enumerate(session.section_titles):
        db_section = models.Section(
            session=db_session,
            idx=section_index,
        )
        db.add(db_section)

        db_section_body = models.SectionBody(
            section=db_section,
            language=language,
            user_id=user.id,
            title=section_title,
        )
        db.add(db_section_body)

        for activity in activities[section_index]:
            db_section.activities.append(activity)

    db.commit()
    db.refresh(db_session)
    return db_session


def get_sessions_by_user(
    db: Session, 
    user_id: int
) -> List[models.Session]:
    return db.query(models.Session).filter(models.Session.user_id == user_id).all()


def get_session_images(db: Session, session_id: int):
    return db.query(Image).filter(Image.session_id == session_id).all()


def get_session_thumbnail(db: Session, session_id: int) -> Optional[Image]:
    return db.query(Image).filter(
        Image.session_id == session_id,
        Image.is_thumbnail).first()


def fetch_session(db: Session, session_id: int):
    return db.query(models.Session)\
        .filter(models.Session.id == session_id)\
        .first()

"""
NOTE: This function is not tested.
"""
def get_session_body(db: Session, session_id: int, language_id: int):
    return db.query(models.SessionBody)\
        .filter(models.SessionBody.session_id == session_id, models.SessionBody.language_id == language_id)\
        .first()
"""
NOTE: This function is not tested.
"""
def get_section_body(db: Session, section_id: int, language_id: int):
    return db.query(models.SectionBody)\
        .filter(models.SectionBody.section_id == section_id, models.SectionBody.language_id == language_id)\
        .first()

def get_sessions(db: Session, skip: int = 0, limit: int = 10):
    total = db.query(models.Session).count()
    return total, db.query(models.Session).offset(skip).limit(limit).all()
        

def update_session(
        db: Session,
        db_session: models.Session,
        session_update: schema.SessionUpdate,
        ):
    """
    Update a session.

    You can only update a session that you own.
    You can only update the metadata of the session, to update the text of the session use the function update_session_language with the correct language_id.
    
    To update the sections of the session, use the functions add_section and update_section.
    """

    db_session.branches.clear()
    attach_named_entities(db=db, names=session_update.branches, model=Branch, collection=db_session.branches)
    db_session.categories.clear()
    attach_named_entities(db=db, names=session_update.categories, model=Category, collection=db_session.categories)

    db.commit()
    return db_session

"""
NOTE: This function is not tested.
Add a section to a session.

You can only add a section to a session that you own.
You can only add a section to a session that has the same language as the original language of the session.
You can specify the index of the section, and the title.

TODO: Write tests
TODO: Add usecase for description
TODO: Add activities
TODO: What to do if the index is already taken?
"""
def add_section(db: Session, session_id: int, user_id: int, section_data: schema.SectionCreate):
    db_session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if db_session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if db_session.user_id != user_id:
        raise HTTPException(status_code=403, detail=f"User not associated with session {db_session.id}")
    
    db_section = models.Section(
        session_id=session_id,
        idx=section_data.idx,
        activities=section_data.selected_activities,
    )
    db.add(db_section)
    db.commit()
    db.refresh(db_section)

    db_section_body = models.SectionBody(
        section_id=db_section.id,
        language_id=db_session.original_language_id,
        user_id=user_id,
        title=section_data.title,
    )
    db.add(db_section_body)
    db.commit()
    db.refresh(db_section_body)
    return db_section

"""
NOTE: This function is not tested.

Update a section in a session.

You can only update a section in a session that you own.
You can only update the metadata of the section, to update the text of the section use the function update_section_language with the correct language_id.

TODO: Write tests
"""
def update_section(db: Session, section_id: int, user_id: int, section_data: schema.SectionCreate):
    db_section = db.query(models.Section).filter(models.Section.id == section_id).first()
    if db_section is None:
        raise HTTPException(status_code=404, detail="Section not found")
    if db_section.user_id != user_id:
        raise HTTPException(status_code=403, detail=f"User not associated with section {db_section.id}")
    
    db_section.idx = section_data.idx
    db_section.activities = section_data.selected_activities
    db.commit()
    db.refresh(db_section)
    return db_section

#Not tested
def add_session_language(db: Session, session_id: int, user_id: int, language_id: int, language_data: schema.SessionLanguage):
    db_session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if db_session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    existing_body = db.query(models.SessionBody).filter(
        models.SessionBody.session_id == session_id,
        models.SessionBody.language_id == language_id
    ).first()
    if existing_body:
        raise HTTPException(status_code=409, detail="Language already exists for this session")
    
    session_body = models.SessionBody(
        session_id=session_id,
        language_id=language_id,
        user_id=user_id,
        title=language_data.title,
        description=language_data.description,
    )
    db.add(session_body)
    db.commit()
    db.refresh(session_body)
    return db_session

#Not tested
def update_session_language(db: Session, session_id: int, user_id: int, language_id: int, language_data: schema.SessionUpdate):
    db_session_body = db.query(models.SessionBody).filter(models.SessionBody.session_id == session_id, models.SessionBody.language_id == language_id).first()
    if db_session_body is None:
        raise HTTPException(status_code=404, detail="Session body not found")
    elif db_session_body.user_id != user_id:
        raise HTTPException(status_code=403, detail=f"User not associated with session body {db_session_body.id}")
    db_session_body.title = language_data.title
    db_session_body.description = language_data.description
    db.commit()
    db.refresh(db_session_body)
    return db_session_body

#Not tested
def add_section_language(db: Session, section_id: int, user_id: int, language_id: int, language_data: schema.SessionLanguage):
    db_section = db.query(models.Section).filter(models.Section.id == section_id).first()
    if db_section is None:
        raise HTTPException(status_code=404, detail="Section not found")
    existing_body = db.query(models.SectionBody).filter(
        models.SectionBody.section_id == section_id,
        models.SectionBody.language_id == language_id
    ).first()
    if existing_body:
        raise HTTPException(status_code=409, detail="Language already exists for this section")
    
    db_section_body = models.SectionBody(
        section_id=section_id,
        language_id=language_id,
        user_id=user_id,
        title=language_data.title,
        description=language_data.description,
    )
    db.add(db_section_body)
    db.commit()
    db.refresh(db_section_body)
    return db_section

#Not tested
def update_section_language(db: Session, section_id: int, user_id: int, language_id: int, language_data: schema.SessionLanguage):
    db_section_body = db.query(models.SectionBody).filter(models.SectionBody.section_id == section_id, models.SectionBody.language_id == language_id).first()
    if db_section_body is None:
        raise HTTPException(status_code=404, detail="Section body not found")
    elif db_section_body.user_id != user_id:
        raise HTTPException(status_code=403, detail=f"User not associated with section body {db_section_body.id}")
    db_section_body.title = language_data.title
    db.commit()
    db.refresh(db_section_body)
    return db_section_body

#Not tested
def delete_session_language(db: Session, session_id: int, language_id: int, user_id: int):
    db_session_body = db.query(models.SessionBody).filter(models.SessionBody.session_id == session_id, models.SessionBody.language_id == language_id).first()
    if db_session_body is None:
        raise HTTPException(status_code=404, detail="Session body not found")
    elif db_session_body.user_id != user_id:
        raise HTTPException(status_code=403, detail=f"User not associated with session body {db_session_body.id}")
    db.delete(db_session_body)
    db.commit()
    return db_session_body

#Not tested
def delete_section_language(db: Session, section_id: int, language_id: int, user_id: int):
    db_section_body = db.query(models.SectionBody).filter(models.SectionBody.section_id == section_id, models.SectionBody.language_id == language_id).first()
    if db_section_body is None:
        raise HTTPException(status_code=404, detail="Section body not found")
    elif db_section_body.user_id != user_id:
        raise HTTPException(status_code=403, detail=f"User not associated with section body {db_section_body.id}")
    db.delete(db_section_body)
    db.commit()
    return db_section_body

def delete_session(db: Session, db_session: int):
    db.delete(db_session)
    db.commit()
    return db_session


def session_search(
        db: Session,
        params: SearchParamaters,
        skip: int = 0,
        limit: int = 20):
    # Aliases for the tables we need to join explicitly
    section_alias = aliased(Section)
    activity_alias = aliased(Activity)
    section_body_alias = aliased(SectionBody)
    session_body_alias = aliased(SessionBody)
    activity_body_alias = aliased(ActivityBody)

    query = db.query(models.Session)

    # Explicitly join Section, Activity and their bodies with correct join conditions
    query = query.join(section_alias, models.Session.sections)\
                 .join(activity_alias, section_alias.activities)\
                 .join(section_body_alias, section_alias.bodies)\
                 .join(session_body_alias, models.Session.bodies)\
                 .join(activity_body_alias, activity_alias.bodies)

    if params.plaintext:
        query = query.filter(
            or_(
                session_body_alias.title.ilike(f"%{params.plaintext}%"),
                session_body_alias.description.ilike(f"%{params.plaintext}%"),
                section_body_alias.title.ilike(f"%{params.plaintext}%"),
                section_body_alias.description.ilike(f"%{params.plaintext}%"),
                activity_body_alias.name.ilike(f"%{params.plaintext}%"),
                activity_body_alias.description.ilike(f"%{params.plaintext}%"),
                activity_body_alias.adaptations.ilike(f"%{params.plaintext}%"),
                activity_body_alias.tips.ilike(f"%{params.plaintext}%"),
            )
        )

    if params.branch:
        query = query.join(models.Session.branches).filter(
            Branch.name.in_(params.branch))

    if params.environment:
        query = query.join(Activity.environments).filter(
            Environment.name.in_(params.environment))

    if params.skillevel:
        query = query.join(Activity.skill_levels).filter(
            SkillLevel.name.in_(params.skillevel))

    if params.categories:
        query = query.join(Activity.categories).filter(
            Category.name.in_(params.categories))

    if params.focusGroup:
        query = query.join(Activity.focus_groups).filter(
            FocusGroup.name.in_(params.focusGroup))

    if params.disabilities:
        query = query.join(Activity.disabilities).filter(
            Disability.name.in_(params.disabilities))

    # Avoiding cartesian product by ensuring all joins are related
    if params.branch or params.environment or params.skillevel or params.categories or params.focusGroup or params.disabilities:
        query = query.distinct()

    # Calculate total using the same query context
    total = query.with_entities(func.count(distinct(models.Session.id))).scalar()

    # Fetch results with offset and limit
    results = query.offset(skip).limit(limit).all()
    return total, results


def fetch_section(db: Session, section_id: int):
    return db.query(models.Section)\
        .filter(models.Section.id == section_id)\
        .first()

def delete_section(db: Session, section: Section):
    db.delete(section)
    section.session.sections_count -= 1
    db.commit()
    return 

def add_session_language(db: Session, session_id: int, language_id: int):
    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
