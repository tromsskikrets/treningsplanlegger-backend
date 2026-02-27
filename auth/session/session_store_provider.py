from .memory_session_store import MemorySessionStore
from .session_store import SessionStore

# singleton instance
_session_store = MemorySessionStore(
    ttl_seconds=3600,
    cleanup_interval=60,
)

def get_session_store() -> SessionStore:
    return _session_store
