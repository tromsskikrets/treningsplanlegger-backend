

from auth.pkce.PKCE_store import PKCEStore
from auth.pkce.memory_PKCE_store import MemoryPKCEStore


_pkce_store = MemoryPKCEStore()

def get_pkce_store() -> PKCEStore:
    """
    This method is essentially a singelton provider for a pkce store.
    This method can be updated if we want to switch from in memory dict store to something else, for example redis.
    """
    return _pkce_store