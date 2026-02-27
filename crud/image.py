from typing import Optional
from sqlalchemy.orm import Session

from models import Image
from schema.image import UploadImage

# Get image data from db


def get_image_by_id(db: Session, image_id: int) -> Optional[Image]:
    return db.query(Image.image_data).filter(Image.id == image_id).first()


def upload_image(db: Session, images_data: UploadImage) -> Image:
    new_image = Image(
        description=images_data.name,
        image_data=images_data.image_data,
        activity_id=images_data.activity_id,
        session_id=images_data.session_id,
        is_thumbnail=images_data.is_thumbnail
        # size=images_data.size,
        # type=images_data.type,
        # webkitRelativePath=images_data.webkitRelativePath,
        # lastModified=images_data.lastModified,
        # lastModifiedDate=images_data.lastModifiedDate,
    )
    db.add(new_image)
    db.commit()
    db.refresh(new_image)
    return new_image
