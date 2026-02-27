from fastapi import APIRouter, HTTPException, Depends, Query, status
from auth.user.user_provider import get_current_user, require_owner_or_role
from auth.user.user_roles import UserRole
from database import get_db
from sqlalchemy.orm import Session
from dependencies.activity import get_activity_by_id
from dependencies.language import get_language
from dependencies.session import get_session_by_id, require_session_owner_of_section_or_role
import models
from models.misc import Language
from models.session import Section
import schema
from typing import Annotated, List
from crud import session
from endpoints.utils import create_session_response

router = APIRouter()


@router.post("/create/{language_id}", response_model=schema.Session)
def create_session(
    session_data: schema.SessionCreate, 
    current_user: Annotated[schema.User, Depends(get_current_user)],
    language: Language = Depends(get_language),
    db: Session = Depends(get_db)):
    
    if session_data.sections != len(session_data.section_titles):
        raise HTTPException(400, "Number of sections is not the same as number of section titles")
    
    activities = [
        [get_activity_by_id(activity_id.id, db) for activity_id in activity_ids] 
        for activity_ids in session_data.selected_activities
        ]

    db_session = session.create_session(
        db=db, session=session_data, user=current_user, language=language, activities = activities)
    
    return create_session_response(
        db=db,
        session=db_session,
        language_id=language.id
    )

@router.get("/user/{user_id}")
async def get_sessions_by_user(
    user_id: int,
    db: Session = Depends(get_db)
) -> List[schema.Session]:
    sessions = session.get_sessions_by_user(db, user_id)
    return [create_session_response(db, sess, sess.original_language_id) for sess in sessions]


@router.get("/{session_id}/{language_id}", response_model=schema.Session)
def read_session(
    language_id: int, 
    db_session: models.Session = Depends(get_session_by_id),
    db: Session = Depends(get_db)) -> schema.Session:
    
    return create_session_response(db=db, session=db_session, language_id=language_id)


@router.get("/", response_model=schema.SessionPage)
def read_sessions(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    total, sessions = session.get_sessions(db=db, skip=skip, limit=limit)
    return schema.SessionPage(total=total, sessions=sessions)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    db_session: models.Session = Depends(
        require_owner_or_role(
            required_role=UserRole.MODERATOR,
            get_resource=get_session_by_id,
        )
    ), 
    db: Session = Depends(get_db)):

    session.delete_session(db=db, db_session=db_session)


# @router.post("/{session_id}/images")
# async def upload_image_to_Session(
#     session_id: int,
#     is_thumbnail: bool,
#     current_user: Annotated[schema.User, Depends(get_current_user)],
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db)
# ):
#     # Read the file data
#     image_data = await file.read()

#     # Create an image schema object
#     image_info = schema.UploadImage(
#         name=file.filename,
#         image_data=image_data,  # Binary data of the image
#         is_thumbnail=is_thumbnail,
#         session_id=session_id
#     )

#     # Upload the image associated with the activity
#     new_image = image.upload_image(db=db, images_data=image_info)

#     return {"image_id": new_image.id, "message": "Image uploaded successfully"}

# @router.get("/{session_id}/images", response_model=List[schema.Image])
# async def get_all_session_images(
#     session_id: int,
#     db: Session = Depends(get_db)
# ) -> List[int]:
#     return session.get_session_images(db, session_id)

# @router.get("/{session_id}/images/thumbnail", response_model=schema.Image)
# async def get_all_activities(
#     session_id: int,
#     db: Session = Depends(get_db)
# ) -> schema.Image:
#     img = session.get_session_thumbnail(db, session_id)
#     if not img:
#         raise HTTPException(404, "Could no thumbmail registered with activity")
#     return img

@router.put("/{session_id}", response_model=schema.SessionMeta)
async def update_session(
    session_update: schema.SessionUpdate,
    db_session: models.Session = Depends(
        require_owner_or_role(
            required_role=UserRole.MODERATOR,
            get_resource=get_session_by_id,
        )
    ), 
    db: Session = Depends(get_db)
):
    """
    # Update metadata of a session.
    ## Rules
    - You can only update a session that you own.
    - You can only update the metadata of the session, to update the text of the session use the update_session_language endpoint with the correct language_id.
    - To update the sections of the session use the update_session_sections endpoint.

    ---

    - ***TODO***: Write the update_session_language endpoint
    - ***TODO***: Write the update_session_sections endpoint
    """
    return session.update_session(db, db_session, session_update)


@router.post("/search")
def search_sessions(
    search_params: schema.SearchParamaters,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, gt=0),
    db: Session = Depends(get_db)
) -> schema.SessionPage:
    total, sessions = session.session_search(db, search_params, skip, limit)
    return schema.SessionPage(
        total=total,
        sessions=sessions
    )


@router.delete("/section/{section_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_section(
    section: Section = Depends(require_session_owner_of_section_or_role(
        required_role = UserRole.MODERATOR
    )),
    db: Session = Depends(get_db)
):
    if section.session.sections_count == 1:
        raise HTTPException(
                status_code=409,
                detail="Cannot delete the last section; delete the session instead",
            )
    
    session.delete_section(db, section)


@router.get("/bodies")
async def get_all_session_bodies(
    language_id: int = Query(...),
    session_ids: List[int] = Query(...),
    db: Session = Depends(get_db)
):
    """
    # Get the bodies of multiple sessions.
    - Returns a list of sessions with the bodies in the specified language.
    - If a session is not found, it is ignored.
    - If a session body is not found, it is ignored.
    ## TODO
    1. Make this endpoint more efficient by using a single query to get all the sessions.
    """
    sessions = []
    for session_id in session_ids:
        act = session.fetch_session(db, session_id)
        if act is None:
            continue
        try:
            sessions.append(create_session_response(db=db, session=act, language_id=language_id))
        except HTTPException as e:
            if e.status_code == 404:
                continue
            else:
                raise e
    return sessions
