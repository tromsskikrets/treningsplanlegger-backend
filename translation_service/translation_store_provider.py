from pathlib import Path
from openai import AzureOpenAI
from environment import OPENAI_API_KEY, OPENAI_ASSISTANT_ID, OPENAI_AZURE_ENDPOINT, SYSTEM_PROMPT_PATH
from translation_service.memory_translation_store import MemoryTranslationStore
from translation_service.translation_store import TranslationStore

SYSTEM_PROMPT = Path(SYSTEM_PROMPT_PATH).read_text(encoding="utf-8")

# singleton client
_client = AzureOpenAI(
        api_key=OPENAI_API_KEY,
        azure_endpoint=OPENAI_AZURE_ENDPOINT,
        api_version="2024-02-15-preview"
    )

# singleton instance
_translation_store = MemoryTranslationStore(
    client=_client,
    assistant_id=OPENAI_ASSISTANT_ID,
    system_prompt=SYSTEM_PROMPT,
    ttl_seconds=3600,
    cleanup_interval=60,
)

def get_translation_store() -> TranslationStore:
    return _translation_store
