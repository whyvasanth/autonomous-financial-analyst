from __future__ import annotations

from threading import Lock


class RunRegistry:
    def __init__(self) -> None:
        self._lock = Lock()
        self._statuses: dict[str, str] = {}
        self._errors: dict[str, str] = {}

    def set_status(self, run_id: str, status: str, error: str | None = None) -> None:
        with self._lock:
            self._statuses[run_id] = status
            if error:
                self._errors[run_id] = error

    def get_status(self, run_id: str) -> str | None:
        with self._lock:
            return self._statuses.get(run_id)

    def get_error(self, run_id: str) -> str | None:
        with self._lock:
            return self._errors.get(run_id)
