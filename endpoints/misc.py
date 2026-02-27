from fastapi import APIRouter, Depends, HTTPException
from database import get_db
from sqlalchemy.orm import Session
import schema
from crud import misc

router = APIRouter()


@router.get("/branches/", response_model=list[schema.Branch], tags=["Misc"])
def read_branches(db: Session = Depends(get_db)):
    branches = misc.get_all_branches(db)
    return branches


@router.get("/environments/", response_model=list[schema.Environment], tags=["Misc"])
def read_environments(db: Session = Depends(get_db)):
    environments = misc.get_all_environments(db)
    return environments


@router.get("/skill_levels/", response_model=list[schema.SkillLevel], tags=["Misc"])
def read_skill_levels(db: Session = Depends(get_db)):
    skill_levels = misc.get_all_skill_levels(db)
    return skill_levels


@router.get("/categories/", response_model=list[schema.Category], tags=["Misc"])
def read_categories(db: Session = Depends(get_db)):
    categories = misc.get_all_categories(db)
    return categories


@router.get("/focus_groups/", response_model=list[schema.FocusGroup], tags=["Misc"])
def read_focus_groups(db: Session = Depends(get_db)):
    focus_groups = misc.get_all_focus_groups(db)
    return focus_groups


@router.get("/disabilities/", response_model=list[schema.Disability], tags=["Misc"])
def read_disabilities(db: Session = Depends(get_db)):
    disabilities = misc.get_all_disabilities(db)
    return disabilities


@router.get("/equipment/", response_model=list[schema.Equipment], tags=["Misc"])
def read_equipment(db: Session = Depends(get_db)):
    equipment = misc.get_all_equipment(db)
    return equipment

@router.get("/languages/", response_model=list[schema.Language], tags=["Misc"])
def read_languages(db: Session = Depends(get_db)):
    languages = misc.get_all_languages(db)
    return languages

@router.post("/languages/", response_model=schema.Language, tags=["Misc"])
def create_language(language: schema.LanguageCreate, db: Session = Depends(get_db)):
    try:
        return misc.create_language(db, language)
    except Exception as e:
        if "unique constraint" in str(e).lower():
            raise HTTPException(
                status_code=409,
                detail="Language with this name already exists"
            )
        raise e
