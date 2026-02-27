from datetime import datetime, timezone
from database import Base
from sqlalchemy import Column, DateTime, ForeignKey
from sqlalchemy import Integer, String, Table, Text
from sqlalchemy.orm import relationship, mapped_column, Mapped
from .session import section_activities

# Association tables for many-to-many relationships
activity_branch = Table('activity_branch', Base.metadata,
                        Column('activity_id', Integer, ForeignKey(
                            'activities.id'), primary_key=True),
                        Column('branch_id', Integer, ForeignKey(
                            'branches.id'), primary_key=True)
                        )

activity_environment = Table('activity_environment', Base.metadata,
                             Column('activity_id', Integer, ForeignKey(
                                 'activities.id'), primary_key=True),
                             Column('environment_id', Integer, ForeignKey(
                                 'environments.id'), primary_key=True)
                             )

activity_skill_level = Table('activity_skill_level', Base.metadata,
                             Column('activity_id', Integer, ForeignKey(
                                 'activities.id'), primary_key=True),
                             Column('skill_level_id', Integer, ForeignKey(
                                 'skill_levels.id'), primary_key=True)
                             )

activity_category = Table('activity_category', Base.metadata,
                          Column('activity_id', Integer, ForeignKey(
                              'activities.id'), primary_key=True),
                          Column('category_id', Integer, ForeignKey(
                              'categories.id'), primary_key=True)
                          )

activity_focus_group = Table('activity_focus_group', Base.metadata,
                             Column('activity_id', Integer, ForeignKey(
                                 'activities.id'), primary_key=True),
                             Column('focus_group_id', Integer, ForeignKey(
                                 'focus_groups.id'), primary_key=True)
                             )

activity_disability = Table('activity_disability', Base.metadata,
                            Column('activity_id', Integer, ForeignKey(
                                'activities.id'), primary_key=True),
                            Column('disability_id', Integer, ForeignKey(
                                'disabilities.id'), primary_key=True)
                            )

activity_equipment = Table('activity_equipment', Base.metadata,
                           Column('activity_id', Integer, ForeignKey(
                               'activities.id'), primary_key=True),
                           Column('equipment_id', Integer, ForeignKey(
                               'equipment.id'), primary_key=True)
                           )


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    videoUrl: Mapped[str | None] = mapped_column(String, nullable=True)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    last_edited = Column(DateTime, default=lambda: datetime.now(
        timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    sections = relationship(
        "Section",
        secondary=section_activities,
        back_populates="activities")
    images = relationship(
        "Image",
        back_populates="activity",
        cascade="all, delete-orphan")
    branches = relationship(
        "Branch",
        secondary=activity_branch,
        back_populates="activities")
    environments = relationship(
        "Environment",
        secondary=activity_environment,
        back_populates="activities")
    skill_levels = relationship(
        "SkillLevel",
        secondary=activity_skill_level,
        back_populates="activities")
    categories = relationship(
        "Category",
        secondary=activity_category,
        back_populates="activities")
    focus_groups = relationship(
        "FocusGroup",
        secondary=activity_focus_group,
        back_populates="activities")
    disabilities = relationship(
        "Disability",
        secondary=activity_disability,
        back_populates="activities")
    equipment = relationship(
        "Equipment",
        secondary=activity_equipment,
        back_populates="activities")
    
    original_language_id: Mapped[int] = mapped_column(Integer, ForeignKey('languages.id'), nullable=False)

    # Relationship back to User
    user = relationship("User", back_populates="activities")
    bodies = relationship("ActivityBody", back_populates="activity", cascade="all,delete")

    def __repr__(self):
        return f"<Activity(User={self.user_id}, id={self.id}, branch={self.branches})>"


class ActivityBody(Base):
    __tablename__ = "activity_bodies"

    activity_id: Mapped[int] = mapped_column('activity_id', Integer, ForeignKey('activities.id'), primary_key=True)
    language_id: Mapped[int] = mapped_column('language_id', Integer, ForeignKey('languages.id'), primary_key=True)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)

    name: Mapped[str] = mapped_column(String, index=True)
    description: Mapped[str] = mapped_column(Text)
    adaptations: Mapped[str | None] = mapped_column(Text)
    tips: Mapped[str | None] = mapped_column(Text)

    user = relationship("User", back_populates="activity_bodies")
    activity = relationship("Activity", back_populates="bodies")
    language = relationship("Language")
