from typing import List, Optional
from sqlalchemy.orm import Session, selectinload, aliased
from models import Activity, Image, ActivityBody
from models.misc import Branch, Disability, Environment
from models.misc import Equipment, FocusGroup, Category, SkillLevel
from schema import ActivityCreate
import schema
from schema.utils import SearchParamaters

def attach_named_entities(
    *,
    db: Session,
    names: Optional[list[str]],
    model,
    collection,
):
    if not names:
        return

    existing = db.query(model).filter(model.name.in_(names)).all()
    existing_map = {e.name: e for e in existing}

    for name in names:
        entity = existing_map.get(name)
        if not entity:
            entity = model(name=name)
            db.add(entity)
        collection.append(entity)

def create_activity(
    db: Session,
    activity_data: ActivityCreate,
    user: schema.User,
) -> Activity:

    new_activity = Activity(
        user_id=user.id,
        videoUrl=activity_data.videoUrl,
        original_language_id=activity_data.language_id,
    )

    attach_named_entities(
        db=db,
        names=activity_data.branches,
        model=Branch,
        collection=new_activity.branches,
    )
    attach_named_entities(
        db=db,
        names=activity_data.environments,
        model=Environment,
        collection=new_activity.environments,
    )
    attach_named_entities(
        db=db,
        names=activity_data.skill_levels,
        model=SkillLevel,
        collection=new_activity.skill_levels,
    )
    attach_named_entities(
        db=db,
        names=activity_data.categories,
        model=Category,
        collection=new_activity.categories,
    )
    attach_named_entities(
        db=db,
        names=activity_data.focus_groups,
        model=FocusGroup,
        collection=new_activity.focus_groups,
    )
    attach_named_entities(
        db=db,
        names=activity_data.disabilities,
        model=Disability,
        collection=new_activity.disabilities,
    )
    attach_named_entities(
        db=db,
        names=activity_data.equipment,
        model=Equipment,
        collection=new_activity.equipment,
    )

    db.add(new_activity)
    db.flush()  # assign new_activity.id

    new_activity_body = ActivityBody(
        activity_id=new_activity.id,
        user_id=user.id,
        language_id=activity_data.language_id,
        name=activity_data.name,
        description=activity_data.description,
        adaptations=activity_data.adaptations,
        tips=activity_data.tips,
    )

    db.add(new_activity_body)
    db.commit()

    db.refresh(new_activity)
    return new_activity

def get_all_activities(db: Session, skip: int = 0, limit: int = 20):
    total = db.query(Activity).count()
    activities = db.query(Activity).offset(skip).limit(limit).all()
    return total, activities

def get_activity_images(db: Session, activity_id: int):
    return db.query(Image).filter(Image.activity_id == activity_id).all()


def get_activity_thumbnail(db: Session, activity_id: int) -> Optional[Image]:
    return db.query(Image).filter(Image.activity_id == activity_id,
                                  Image.is_thumbnail).first()


def fetch_activity_by_id(activity_id: int, db: Session) -> Activity | None:
    return db.query(Activity).filter(Activity.id == activity_id).first()

def get_activities_with_bodies(
    db: Session,
    activity_ids: list[int],
    language_id: int,
):
    return (
        db.query(Activity)
        .join(ActivityBody)
        .filter(
            Activity.id.in_(activity_ids),
            ActivityBody.language_id == language_id,
        )
        .options(selectinload(Activity.bodies))
        .all()
    )

def get_activities_by_ids(
    db: Session,
    activity_ids: list[int],
):
    return (
        db.query(Activity)
        .filter(Activity.id.in_(activity_ids))
        .all()
    )

def get_activities_by_user(
    db: Session, 
    user_id: int
) -> List[Activity]:
    return db.query(Activity).filter(Activity.user_id == user_id).all()


"""
NOTE: This function is not tested.

Get the body of an activity in a specific language
"""
def fetch_activity_body(db: Session, activity_id: int, language_id: int):
    return db.query(ActivityBody).filter(ActivityBody.activity_id == activity_id, ActivityBody.language_id == language_id).first()

def add_activity_language(
        db: Session,
        activity: Activity,
        user_id: int,
        language_id: int,
        language_data: schema.ActivityBody):
    activity_body = ActivityBody(
        activity_id=activity.id,
        language_id=language_id,
        user_id=user_id,

        name=language_data.name,
        description=language_data.description,
        adaptations=language_data.adaptations,
        tips=language_data.tips,
    )
    db.add(activity_body)
    db.commit()
    db.refresh(activity_body)
    return activity_body


def update_activity_language(
        db: Session,
        activity_body: ActivityBody,
        language_data: schema.ActivityBody):

    activity_body.name = language_data.name
    activity_body.description = language_data.description
    activity_body.adaptations = language_data.adaptations
    activity_body.tips = language_data.tips

    db.commit()
    db.refresh(activity_body)
    return activity_body


def delete_activity_language(
        db: Session,
        target_activity_body: ActivityBody
        ):
    db.delete(target_activity_body)
    db.commit()
    return target_activity_body


def update_activity(db: Session, activity: Activity, updated_data: ActivityCreate):
    activity.branches.clear()
    attach_named_entities(db=db, names=updated_data.branches, model=Branch, collection=activity.branches)

    activity.environments.clear()
    attach_named_entities(db=db, names=updated_data.environments, model=Environment, collection=activity.environments)

    activity.skill_levels.clear()
    attach_named_entities(db=db, names=updated_data.skill_levels, model=SkillLevel, collection=activity.skill_levels)

    activity.categories.clear()
    attach_named_entities(db=db, names=updated_data.categories, model=Category, collection=activity.categories)

    activity.focus_groups.clear()
    attach_named_entities(db=db, names=updated_data.focus_groups, model=FocusGroup, collection=activity.focus_groups)

    activity.disabilities.clear()
    attach_named_entities(db=db, names=updated_data.disabilities, model=Disability, collection=activity.disabilities)

    activity.equipment.clear()
    attach_named_entities(db=db, names=updated_data.equipment, model=Equipment, collection=activity.equipment)

    # Update simple fields
    activity.videoUrl = updated_data.videoUrl

    db.commit()
    db.refresh(activity)
    return activity



def delete_activity(db: Session, activity: Activity):
    if activity:
        db.delete(activity)
        db.commit()
    return activity



def activity_search(
    db: Session,
    search_params: SearchParamaters,
    skip: int = 0,
    limit: int = 20
):
    query = db.query(Activity)

    # Plaintext search across activity bodies
    if search_params.plaintext:
        query = query.join(Activity.bodies).filter(
            (ActivityBody.name.ilike(f"%{search_params.plaintext}%")) |
            (ActivityBody.description.ilike(f"%{search_params.plaintext}%")) |
            (ActivityBody.adaptations.ilike(f"%{search_params.plaintext}%")) |
            (ActivityBody.tips.ilike(f"%{search_params.plaintext}%"))
        )

    # Helper to add filters for many-to-many relations
    def filter_m2m(attribute, names):
        if names:
            alias = aliased(attribute.property.mapper.class_)
            return query.join(alias, getattr(Activity, attribute.key)).filter(alias.name.in_(names))
        return query

    query = filter_m2m(Activity.branches, search_params.branch)
    query = filter_m2m(Activity.environments, search_params.environment)
    query = filter_m2m(Activity.skill_levels, search_params.skillevel)
    query = filter_m2m(Activity.categories, search_params.categories)
    query = filter_m2m(Activity.focus_groups, search_params.focusGroup)
    query = filter_m2m(Activity.disabilities, search_params.disabilities)

    # Avoid duplicates caused by joins
    query = query.distinct(Activity.id)

    total = query.count()
    results = query.offset(skip).limit(limit).all()

    return total, results
