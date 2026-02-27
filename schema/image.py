from typing import Optional
from pydantic import BaseModel


class ImageBase(BaseModel):
    name: str
    description: Optional[str] = None
    is_thumbnail: bool
    activity_id: Optional[int] = None
    session_id: Optional[int] = None


class UploadImage(ImageBase):
    image_data: bytes


class Image(BaseModel):
    id: int

    class Config:
        from_attributes = True
