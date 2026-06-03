import json
from pathlib import Path

from msal import TokenCache


class LocalTokenCache(TokenCache):
    """Persist MSAL token cache data to a local JSON file."""

    def __init__(self, cache_location: str):
        super().__init__()
        self._cache_location = Path(cache_location)
        self._has_state_changed = False

        if not self._cache_location.exists():
            self._cache_location.parent.mkdir(parents=True, exist_ok=True)
            with self._lock:
                if not self._cache_location.exists():
                    with self._cache_location.open("w", encoding="utf-8") as file:
                        json.dump({}, file)
        else:
            with self._lock:
                with self._cache_location.open("r", encoding="utf-8") as file:
                    self._cache = json.load(file)

    def add(self, event, **kwargs):
        super().add(event, **kwargs)
        self._has_state_changed = True

    def modify(self, credential_type, old_entry, new_key_value_pairs=None):
        super().modify(credential_type, old_entry, new_key_value_pairs)
        self._has_state_changed = True

    def serialize(self):
        """Write the cache to disk only when MSAL has changed it."""
        if self._has_state_changed:
            with self._lock:
                if self._has_state_changed:
                    with self._cache_location.open("w", encoding="utf-8") as file:
                        json.dump(self._cache, file)
                    self._has_state_changed = False
        return json.dumps(self._cache)
