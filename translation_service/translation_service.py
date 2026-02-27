import asyncio
from enum import Enum
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketException
from pydantic import BaseModel
from auth.user.user_provider import get_current_user
from dependencies.language import get_language

from models.misc import Language
from translation_service.translation_store import TranslationError, TranslationNotFound, TranslationNotReady, TranslationResult, TranslationStore
from translation_service.translation_store_provider import get_translation_store

router = APIRouter()


@router.get("/{thread_id}", tags=["Translation"], dependencies=[Depends(get_current_user)])
async def get_translation_assistant(thread_id: str, translation_store: TranslationStore = Depends(get_translation_store)) -> TranslationResult:
    """
    Get the result of a translation run. The result is deleted after the request is completed.

    Returns:
        Status:
            - 200: The run has completed.
            - 202: The run is not completed, view the websocket /ws/{thread_id} endpoint to get the status of the run.
        Result:
            - The result of the translation run.
    """
    
    try:
        result = translation_store.get_result(thread_id)
        translation_store.delete(thread_id)
        return result
    except TranslationNotFound:
        raise HTTPException(status_code=404, detail="Translation expired or already retrieved")
    except TranslationNotReady:
        raise HTTPException(status_code=202, detail="Run not completed")
    except TranslationError as e:
        raise HTTPException(status_code=502, detail=str(e))

class TranslationStatus(Enum):
    COMPLETED = "completed"
    IN_PROGRESS = "in_progress"

@router.websocket("/ws/{thread_id}")
async def websocket_endpoint(websocket: WebSocket, thread_id: str):
    """
    Websocket endpoint to get the status of a translation run.
    To get the result of the run, use the GET /{thread_id} endpoint.

    Returns:
        - status: The status of the run.
    Statuses:
        - queued: The run has been queued.
        - in_progress: The run is in progress.
        - cancelling: The run is cancelling.
        - completed: The run has completed.
    Errors:
        - 4404: Thread id not found.
    """

    await websocket.accept()

    translation_store = get_translation_store()

    status = TranslationStatus.IN_PROGRESS

    while status != TranslationStatus.COMPLETED:
        await asyncio.sleep(1)
        try:
            translation_store.get_result(thread_id)
            status = TranslationStatus.COMPLETED
        except TranslationNotFound:
            raise WebSocketException(code=4404, reason="Thread id not found")
        except TranslationNotReady:
            await websocket.send_text(f"{{status: {status.value}}}")
   
    await websocket.send_text(f"{{status: {status.value}}}")
    await websocket.close()


class TranslationRequest(BaseModel):
    text: str

@router.post("/{language_id}", tags=["Translation"], status_code=202, dependencies=[Depends(get_current_user)])
async def translate_text(request: TranslationRequest, language: Language = Depends(get_language), translation_store: TranslationStore = Depends(get_translation_store)):
    """
    Translate text to the given language.

    To get the status of the run, use the websocket `/ws/{thread_id}` endpoint.
    To get the result of the run, use the `GET /{thread_id}` endpoint.

    **Input:**
    - text: The text to translate.
    - language_id: Language id of the language to translate to...Locale code of the language to translate to, following the IETF BCP 47 standard.

    **Returns:**
    - thread_id: The id of the thread.
    """
    return translation_store.start_translation(language, request.text)