from datetime import datetime, timezone
from database import Base
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship, mapped_column, Mapped

# Define the intermediary table for the 
# many-to-many relationship between Session and Branch
session_branch = Table('session_branch', Base.metadata,
                       Column('session_id', Integer, ForeignKey(
                           'sessions.id'), primary_key=True),
                       Column('branch_id', Integer, ForeignKey(
                           'branches.id'), primary_key=True)
                       )

# Define the intermediary table for the
# many-to-many relationship between Session and Category
session_category = Table('session_category', Base.metadata,
                         Column('session_id', Integer, ForeignKey(
                             'sessions.id'), primary_key=True),
                         Column('category_id', Integer, ForeignKey(
                             'categories.id'), primary_key=True)
                         )

# Define the intermediary table for the
# many-to-many relationship between Section and Activity
section_activities = Table(
    "section_activities",
    Base.metadata,
    Column("section_id", Integer, ForeignKey("sections.id"), primary_key=True),
    Column("activity_id", Integer, ForeignKey(
        "activities.id"), primary_key=True),
)


class Session(Base):
    __tablename__ = "sessions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    original_language_id: Mapped[int] = mapped_column(Integer, ForeignKey('languages.id'), nullable=False)

    sections_count: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    last_edited = Column(DateTime, default=lambda: datetime.now(
        timezone.utc), onupdate=lambda: datetime.now(timezone.utc))  # Use timezone-aware datetime

    images = relationship(
        "Image",
        back_populates="session",
        cascade="all, delete-orphan")
    branches = relationship(
        "Branch",
        secondary=session_branch,
        back_populates="sessions")
    categories = relationship(
        "Category",
        secondary=session_category,
        back_populates="sessions")
    sections = relationship(
        "Section",
        back_populates="session",
        cascade="all, delete-orphan")
    bodies = relationship(
        "SessionBody",
        back_populates="session",
        cascade="all, delete-orphan")

    user = relationship("User", back_populates="sessions")
    original_language = relationship("Language")

    def __repr__(self):
        return f"<Session(User={self.user_id}, id={self.id},title={self.bodies[0].title},branches={self.branches})>"


class Section(Base):
    __tablename__ = "sections"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(Integer, ForeignKey("sessions.id"))
    idx: Mapped[int] = mapped_column(Integer, nullable=False)
    activities = relationship(
        "Activity",
        secondary=section_activities,
        back_populates="sections",
    )
    bodies = relationship(
        "SectionBody",
        back_populates="section",
        cascade="all, delete-orphan")
    session = relationship("Session", back_populates="sections")

class SessionBody(Base):
    __tablename__ = "session_bodies"

    session_id: Mapped[int] = mapped_column('session_id', Integer, ForeignKey('sessions.id'), primary_key=True, nullable=False)
    language_id: Mapped[int] = mapped_column('language_id', Integer, ForeignKey('languages.id'), primary_key=True, nullable=False)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)

    last_edited = Column(DateTime, default=lambda: datetime.now(
        timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    description = Column(String, nullable=False)
    title = Column(String, index=True, nullable=False)

    user = relationship("User", back_populates="session_bodies")
    session = relationship("Session", back_populates="bodies")
    language = relationship("Language")


class SectionBody(Base):
    __tablename__ = "section_bodies"

    section_id: Mapped[int] = mapped_column('section_id', Integer, ForeignKey('sections.id'), primary_key=True, nullable=False)
    language_id: Mapped[int] = mapped_column('language_id', Integer, ForeignKey('languages.id'), primary_key=True, nullable=False)
    user_id : Mapped[int] = mapped_column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)


    last_edited = Column(DateTime, default=lambda: datetime.now(
        timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    title = Column(String, index=True)
    description = Column(String, nullable=True)

    user = relationship("User", back_populates="section_bodies")
    section = relationship("Section", back_populates="bodies")
    language = relationship("Language")
