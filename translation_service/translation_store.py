from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from models.misc import Language

class TranslationError(Exception):
    pass

class TranslationNotReady(TranslationError):
    pass

class TranslationNotFound(TranslationError):
    pass

class TranslationStoreEntry(BaseModel):
    expires_at: datetime
    run_id: str

class TranslationResult(BaseModel):
    translation: str
    uncertain_words: List[str]

class TranslationStore(ABC):
    """Abstract base class for session storage"""

    @abstractmethod
    def start_translation(self, language: Language, text: str) -> str:
        pass

    @abstractmethod
    def get_result(self, thread_id: str) -> TranslationResult:
        pass

    @abstractmethod
    def delete(self, thread_id: str) -> None:
        pass
