from database import Base
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship, mapped_column, Mapped
from .activity import activity_skill_level, activity_branch, activity_disability, activity_environment, activity_equipment, activity_focus_group, activity_category
from .session import session_branch, session_category


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, unique=True)
    activities = relationship(
        "Activity", secondary=activity_branch, back_populates="branches")
    sessions = relationship(
        "Session", secondary=session_branch, back_populates="branches")

    def __repr__(self):
        return f'Branch(id: {self.id}, name: {self.name})'


class Environment(Base):
    __tablename__ = "environments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, unique=True)
    activities = relationship(
        "Activity", secondary=activity_environment, back_populates="environments")

    def __repr__(self):
        return f'Environment(id: {self.id}, name: {self.name})'


class SkillLevel(Base):
    __tablename__ = "skill_levels"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, unique=True)
    activities = relationship(
        "Activity", secondary=activity_skill_level, back_populates="skill_levels")

    def __repr__(self):
        return f'SkillLevel(id: {self.id}, name: {self.name})'


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, unique=True)
    activities = relationship(
        "Activity", secondary=activity_category, back_populates="categories")
    sessions = relationship(
        "Session", secondary=session_category, back_populates="categories")

    def __repr__(self):
        return f'Category(id: {self.id}, name: {self.name})'


class FocusGroup(Base):
    __tablename__ = "focus_groups"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, unique=True)
    activities = relationship(
        "Activity", secondary=activity_focus_group, back_populates="focus_groups")

    def __repr__(self):
        return f'FocusGroup(id: {self.id}, name: {self.name})'


class Disability(Base):
    __tablename__ = "disabilities"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, unique=True)
    activities = relationship(
        "Activity", secondary=activity_disability, back_populates="disabilities")

    def __repr__(self):
        return f'Disabilities(id: {self.id}, name: {self.name})'


class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, unique=True)
    activities = relationship(
        "Activity", secondary=activity_equipment, back_populates="equipment")

    def __repr__(self):
        return f'Equipment(id: {self.id}, name: {self.name})'


class Language(Base):
    __tablename__ = "languages"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    name : Mapped[str] = mapped_column(String, index=True, unique=True)

    def __repr__(self):
        return f'Language(id: {self.id}, name: {self.name})'