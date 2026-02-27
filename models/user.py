from auth.user.user_roles import UserRole
from database import Base
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy import Column, String, Integer, Enum

class User(Base):
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(
        Integer, primary_key=True, unique=True, nullable=False, autoincrement=True
    )
    sub = Column(String, unique=True, nullable=False)
    idp = Column(String, nullable=False)
    user_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    role : Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False, default=UserRole.USER)

    activities = relationship(
        "Activity", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship(
        "Session", back_populates="user", cascade="all, delete-orphan")
    activity_bodies = relationship(
        "ActivityBody", back_populates="user", cascade="all, delete-orphan")
    session_bodies = relationship(
        "SessionBody", back_populates="user", cascade="all, delete-orphan")
    section_bodies = relationship(
        "SectionBody", back_populates="user", cascade="all, delete-orphan")
