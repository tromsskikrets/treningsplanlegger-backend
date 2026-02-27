from sqlalchemy import Boolean, Column, ForeignKey, Integer, LargeBinary, Text
from sqlalchemy.orm import relationship

from database import Base


class Image(Base):
    __tablename__ = 'images'

    id = Column(Integer, primary_key=True, autoincrement=True)
    description = Column(Text, nullable=True)
    image_data = Column(LargeBinary, nullable=False)
    is_thumbnail = Column(Boolean, default=False)
    activity_id = Column(Integer, ForeignKey('activities.id'), nullable=True)
    session_id = Column(Integer, ForeignKey('sessions.id'), nullable=True)

    activity = relationship("Activity", back_populates="images")
    session = relationship("Session", back_populates="images")

    def __repr__(self):
        return f"<Image(id={self.id}, description={self.description})>"
