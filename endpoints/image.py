from io import BytesIO
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from crud.image import get_image_by_id
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter()


@router.get("/{image_id}", tags=['Image'])
async def stream_image(
    image_id: int,
    db: Session = Depends(get_db)
):
    db_image = get_image_by_id(db, image_id)
    if not db_image:
        raise HTTPException(status_code=404, detail="Image not found")

    # Serve the image as a streaming response
    return StreamingResponse(BytesIO(db_image.image_data), media_type="image/jpeg")
