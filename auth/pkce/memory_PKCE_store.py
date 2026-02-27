from typing import Dict, Optional
from datetime import datetime, timedelta, timezone
import secrets
import hashlib
import base64
import threading
import time

from auth.pkce.PKCE_store import PKCEState, PKCEStore

class MemoryPKCEStore(PKCEStore):
    def __init__(self, ttl_seconds: int = 300, cleanup_interval: int = 60):
        self.ttl_seconds = ttl_seconds
        self.login_states: Dict[str, PKCEState] = {}
        self.cleanup_interval = cleanup_interval
        # Start background cleanup thread
        threading.Thread(target=self._cleanup_loop, daemon=True).start()

    def generate_state(self) -> str:
        return secrets.token_urlsafe(32)

    def generate_verifier(self) -> str:
        return secrets.token_urlsafe(64)

    def generate_challenge(self, code_verifier: str) -> str:
        digest = hashlib.sha256(code_verifier.encode()).digest()
        return base64.urlsafe_b64encode(digest).rstrip(b'=').decode('utf-8')

    def store(self, state: str, code_verifier: str, redirect_to: Optional[str] = None):
        self.login_states[state] = PKCEState(
            code_verifier=code_verifier,
            expires_at=datetime.now(timezone.utc) + timedelta(seconds=self.ttl_seconds),
            redirect_to=redirect_to
        )

    def pop(self, state: str) -> Optional[PKCEState]:
        entry = self.login_states.pop(state, None)
        if not entry:
            return None
        if entry.expires_at < datetime.now(timezone.utc):
            return None
        return entry

    def _cleanup_loop(self):
        while True:
            now = datetime.now(timezone.utc)
            expired_keys = [k for k, v in self.login_states.items() if v.expires_at < now]
            for k in expired_keys:
                self.login_states.pop(k, None)
            time.sleep(self.cleanup_interval)