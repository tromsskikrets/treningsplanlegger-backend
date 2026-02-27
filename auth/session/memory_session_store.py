import secrets
import threading
import time
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Tuple

from .session_store import SessionStore
from .session_model import UserSession

from environment import SESSION_TTL

class MemorySessionStore(SessionStore):
    def __init__(self, ttl_seconds: int = 3600, cleanup_interval: int = 60):
        self.ttl_seconds = ttl_seconds
        self.cleanup_interval = cleanup_interval
        self.sessions: Dict[str, UserSession] = {}

        threading.Thread(target=self._cleanup_loop, daemon=True).start()

    def create(self, user_id: int, sub: str) -> Tuple[str, UserSession]:
        now = datetime.now(timezone.utc)

        session = UserSession(
            user_id=user_id,
            sub=sub,
            created_at=now,
            expires_at=now + timedelta(minutes=SESSION_TTL),
        )
        session_id = secrets.token_urlsafe(32)

        self.sessions[session_id] = session
        return session_id, session

    def get(self, session_id: str) -> Optional[UserSession]:
        session = self.sessions.get(session_id)
        if not session:
            return None

        if session.expires_at < datetime.now(timezone.utc):
            self.delete(session_id)
            return None

        return session

    def delete(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)

    def _cleanup_loop(self):
        while True:
            now = datetime.now(timezone.utc)
            expired = [
                sid for sid, s in self.sessions.items()
                if s.expires_at < now
            ]
            for sid in expired:
                self.sessions.pop(sid, None)
            time.sleep(self.cleanup_interval)
