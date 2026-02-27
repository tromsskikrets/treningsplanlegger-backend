from fastapi import APIRouter, Depends, Query, status
from auth.user.user_provider import get_current_user, require_owner_or_role
from auth.user.user_roles import UserRole
from database import get_db
from sqlalchemy.orm import Session
from dependencies.activity import get_activity_by_id, require_activity_or_body_owner_or_role
from dependencies.language import require_activity_language_not_exists, get_language
from endpoints.utils import create_activity_response
from models.activity import Activity, ActivityBody
import schema
from typing import Annotated, List
from crud import activity

router = APIRouter()


@router.get("/")
async def get_all_activities(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, gt=0),  # Default limit is set to 20
    db: Session = Depends(get_db)
) -> schema.ActivityPage:
    total, activities = activity.get_all_activities(db, skip=skip, limit=limit)
    return schema.ActivityPage(
        total=total,
        activities=activities
    )

@router.get("/user/{user_id}")
async def get_activities_by_user(
    user_id: int,
    db: Session = Depends(get_db)
) -> List[schema.Activity]:
    activites = activity.get_activities_by_user(db, user_id)
    return [create_activity_response(db, act, act.original_language_id) for act in activites]

@router.post("/")
async def create_activity(
    activity_data: schema.ActivityCreate,
    current_user: Annotated[schema.User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):  
    get_language(activity_data.language_id, db)
    return create_activity_response(
        db=db,
        activity=activity.create_activity(
            db=db,
            activity_data=activity_data,
            user=current_user),
        language_id=activity_data.language_id
    )


# @router.post("/{activity_id}/images")
# async def upload_image_to_activity(
#     activity_id: int,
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
#         activity_id=activity_id
#     )

#     # Upload the image associated with the activity
#     new_image = image.upload_image(db=db, images_data=image_info)

#     return {"image_id": new_image.id, "message": "Image uploaded successfully"}

# @router.get("/{activity_id}/images", response_model=List[schema.Image])
# async def get_all_activity_images(
#     activity_id: int,
#     db: Session = Depends(get_db)
# ) -> List[int]:
#     return activity.get_activity_images(db, activity_id)


# @router.get("/{activity_id}/images/thumbnail", response_model=schema.Image)
# async def get_activity_thumbnail(
#     activity_id: int,
#     db: Session = Depends(get_db)
# ) -> schema.Image:
#     img = activity.get_activity_thumbnail(db, activity_id)
#     if not img:
#         raise HTTPException(
#             404, f"No thumbmail registered with activity_id: {activity_id}")
#     return img

@router.get("/{activity_id}/{language_id}", response_model=schema.Activity)
async def get_activity(
    language_id: int,
    target_activity: Activity = Depends(get_activity_by_id),
    db: Session = Depends(get_db)
):
    return create_activity_response(db=db, activity=target_activity, language_id=language_id)

@router.get("/bodies")
def get_all_activity_bodies(
    language_id: int = Query(...),
    activity_ids: list[int] = Query(...),
    db: Session = Depends(get_db),
):
    activities = activity.get_activities_with_bodies(
        db=db,
        activity_ids=activity_ids,
        language_id=language_id,
    )

    return [
        create_activity_response(
            db=db,
            activity=activity,
            language_id=language_id,
        )
        for activity in activities
    ]


@router.post("/search")
async def search_activity(
    search_params: schema.SearchParamaters,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, gt=0),
    db: Session = Depends(get_db)
) -> schema.ActivityPage:
    total, activities = activity.activity_search(
        db, search_params, skip, limit)
    return schema.ActivityPage(
        total=total,
        activities=activities
    )

@router.put("/{activity_id}")
async def update_activity(
    activity_data: schema.ActivityCreate,
    target_activity: Activity =  Depends(
        require_owner_or_role(
            required_role=UserRole.MODERATOR,
            get_resource=get_activity_by_id
        )
        ),
    db: Session = Depends(get_db)
):
    """
    # Update an activity.
    - Updates only the metadata of the activity.
    - Does not update the activity body, to update the body use the `/{activity_id}/body/{language_id}` endpoint
    """
    return activity.update_activity(
        db,
        target_activity,
        activity_data
    )

@router.post("/{activity_id}/body/{language_id}",  
             status_code=status.HTTP_201_CREATED,
             dependencies=[
                Depends(get_language),
                Depends(require_activity_language_not_exists)
             ])
async def create_activity_body(
    language_id: int,
    body_data: schema.ActivityBody,
    current_user: Annotated[schema.User, Depends(get_current_user)],
    target_activity: Activity =  Depends(get_activity_by_id),
    db: Session = Depends(get_db)
):
    new_body = activity.add_activity_language(db, target_activity, current_user.id,language_id, body_data)
    return create_activity_response(db=db, activity=target_activity, language_id=body_data.language_id, activity_body=new_body)

@router.put("/{activity_id}/body/{language_id}")
async def update_activity_body(
    body_data: schema.ActivityBody,
    target_activity_body: ActivityBody = Depends(require_activity_or_body_owner_or_role(
        required_role=UserRole.MODERATOR,
    )),
    db: Session = Depends(get_db)
):
    """
    # Update the body of an activity.
    - Updates only the body of the activity.
    - Does not update the metadata of the activity, to update the metadata use the PUT `/{activity_id}` endpoint
    """
    activity.update_activity_language(db, target_activity_body, body_data)
    return create_activity_response(db=db, activity=target_activity_body.activity, language_id=target_activity_body.language_id)

@router.delete("/{activity_id}/body/{language_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_activity_body(
    target_activity_body: ActivityBody = Depends(require_activity_or_body_owner_or_role(
        required_role=UserRole.MODERATOR,
    )),
    db: Session = Depends(get_db)
):
    """
    # Delete the body of an activity.
    - Deletes only the body of the activity.
    - Does not delete the metadata of the activity, to delete the whole activity use the DELETE `/{activity_id}` endpoint
    """
    activity.delete_activity_language(db, target_activity_body)


@router.delete("/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_activity(
    target_activity: Activity =  Depends(
        require_owner_or_role(
            required_role=UserRole.MODERATOR,
            get_resource=get_activity_by_id
        )
    ),
    db: Session = Depends(get_db)
):
    """
    # Delete an activity.
    - Deletes the activity, metadata and all activity bodies related to the target.
    """
    activity.delete_activity(
        db,
        activity=target_activity
    )
