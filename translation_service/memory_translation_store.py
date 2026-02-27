import json
import threading
import time
from datetime import datetime, timedelta, timezone

from openai import AzureOpenAI
from openai.types.beta import Thread
from openai.types.beta.threads import Run
from pydantic import ValidationError

from models.misc import Language
from translation_service.translation_store import TranslationError, TranslationNotFound, TranslationNotReady, TranslationResult, TranslationStore, TranslationStoreEntry

class MemoryTranslationStore(TranslationStore):
    def __init__(self, client: AzureOpenAI, assistant_id: str, system_prompt: str, ttl_seconds: int = 3600, cleanup_interval: int = 60):

        self.client = client
        self.assistant_id = assistant_id

        self.ttl_seconds = timedelta(seconds=ttl_seconds)
        self.cleanup_interval = cleanup_interval

        self.thread_runs: dict[str, TranslationStoreEntry] = {}
        self._lock = threading.Lock()

        self.system_prompt = system_prompt
        
        #Check for valid assistant ID
        try:
            client.beta.assistants.retrieve(assistant_id)
        except Exception as e:
            raise RuntimeError(f"Invalid OPENAI_ASSISTANT_ID: {assistant_id}") from e

        # Ensure assistant instructions are correct
        client.beta.assistants.update(
            assistant_id=self.assistant_id,
            instructions=system_prompt,
        )

        threading.Thread(target=self._cleanup_loop, daemon=True).start()

    def _add_run(self, thread: Thread, run: Run):
        now = datetime.now(timezone.utc)

        with self._lock:
            self.thread_runs[thread.id] = TranslationStoreEntry(
            run_id=run.id,
            expires_at=now + self.ttl_seconds
        )

    def _get_run_id(self, thread_id: str) -> str:
        with self._lock:
            entry = self.thread_runs.get(thread_id)
            if entry is None:
                raise TranslationNotFound(f"Unknown thread id: {thread_id}")
        return entry.run_id
        
    def _get_run(self, thread_id: str) -> Run:
        run_id = self._get_run_id(thread_id)
        return self.client.beta.threads.runs.retrieve(
            thread_id=thread_id,
            run_id=run_id
        )
    
    def _remove_thread(self, thread_id: str):
        with self._lock:
            tid = self.thread_runs.pop(thread_id, None)
        if tid is not None:
            self.client.beta.threads.delete(thread_id=thread_id)

    def start_translation(self, language: Language, text: str) -> str:
        thread = self.client.beta.threads.create()

        self.client.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=f"Translate to {language.name}\n{text}",
        )

        run = self.client.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=self.assistant_id,
            response_format={"type": "json_object"},
        )

        self._add_run(thread, run)
        return thread.id

    def get_result(self, thread_id: str) -> TranslationResult:
        """
        Fetches translation result.
        """
        run = self._get_run(thread_id)
        
        if run.status != "completed":
            raise TranslationNotReady("Translation not ready")
        
        
        messages = self.client.beta.threads.messages.list(thread_id=thread_id)

        # Find the last assistant message
        assistant_message = next(
            (
                m for m in messages.data
                if m.role == "assistant"
                and m.content
                and m.content[0].type == "text"
            ),
            None,
        )

        if assistant_message is None:
            raise TranslationError("No assistant message found")

        raw_text = assistant_message.content[0].text.value.strip()

        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError as e:
            raise TranslationError(
                f"Invalid JSON returned by assistant: {raw_text}"
            ) from e

        try:
            return TranslationResult.model_validate(data)
        except ValidationError as e:
            raise TranslationError(
                f"Assistant response does not match schema: {data}"
            ) from e

    def delete(self, thread_id: str) -> None:
        self._remove_thread(thread_id)

    def _cleanup_loop(self):
        while True:
            now = datetime.now(timezone.utc)
            with self._lock:
                expired = [
                    tid for tid, s in self.thread_runs.items()
                    if s.expires_at < now
                ]
            for tid in expired:
                self._remove_thread(tid)
            time.sleep(self.cleanup_interval)
