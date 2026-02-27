from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Branch, Environment, SkillLevel, Category, FocusGroup, Disability, Equipment, Language
from schema.misc import LanguageCreate
from sqlalchemy.exc import IntegrityError

def get_all_branches(session: Session):
    return session.query(Branch).all()


def get_all_environments(session: Session):
    return session.query(Environment).all()


def get_all_skill_levels(session: Session):
    return session.query(SkillLevel).all()


def get_all_categories(session: Session):
    return session.query(Category).all()


def get_all_focus_groups(session: Session):
    return session.query(FocusGroup).all()


def get_all_disabilities(session: Session):
    return session.query(Disability).all()


def get_all_equipment(session: Session):
    return session.query(Equipment).all()


def get_all_languages(session: Session):
    return session.query(Language).all()

def fetch_language(db: Session, language_id: int) -> Language:
    language = db.get(Language, language_id)
    if language is None:
        raise ValueError("Language not found")
    return language

def create_language(session: Session, language_data: LanguageCreate):
    db_language = Language(name=language_data.name)
    session.add(db_language)
    try:
        session.commit()
        session.refresh(db_language)
        return db_language
    except IntegrityError:
        session.rollback()
        raise
