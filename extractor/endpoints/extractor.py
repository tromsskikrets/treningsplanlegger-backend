from fastapi.responses import StreamingResponse
from io import BytesIO
from pydantic import BaseModel
import base64
import json
from ..services.activity_extract import process_pdf_blob
import uuid
import asyncio
from fastapi import HTTPException, status, BackgroundTasks, APIRouter
from ..services.shared import processing_locks, processing_results
from ..fetch_db_fields import fetch_db_fields, clean_db_fields

router = APIRouter()

class BlobRequest(BaseModel):
    blob_data: str

@router.post("/")
async def upload_file(request: BlobRequest, background_tasks: BackgroundTasks):
    try:
        task_id = str(uuid.uuid4())
        processing_results[task_id] = []
        processing_locks[task_id] = asyncio.Lock()

        try:
            pdf_bytes = base64.b64decode(request.blob_data)
        except base64.binascii.Error:
            raise HTTPException(status_code=400, detail="Invalid Base64 string.")

        pdf_blob = BytesIO(pdf_bytes)
        db_fields_and_data = fetch_db_fields()
        db_fields_and_data = clean_db_fields(db_fields_and_data)

        # Start background processing task
        background_tasks.add_task(process_pdf_blob, pdf_blob, task_id, db_fields_and_data)
        return {"task_id": task_id}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while uploading and processing the file."
        )


@router.get("/stream/{task_id}")
async def stream_activities(task_id: str):
    if task_id not in processing_results:
        raise HTTPException(status_code=404, detail="Task ID not found")

    async def event_stream():
        while True:
            async with processing_locks[task_id]:
                if processing_results[task_id]:
                    # Stream all available results in the buffer
                    while processing_results[task_id]:
                        result = processing_results[task_id].pop(0)
                        yield f"data: {json.dumps(result)}\n\n"
                        

            await asyncio.sleep(0.5)  # Throttle to prevent busy looping

    return StreamingResponse(event_stream(), media_type="text/event-stream")
