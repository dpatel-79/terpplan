"""Thin, polite JSON client shared by every API we call.

Waits at least `min_interval` seconds between requests and retries
temporary failures with exponential backoff.
"""
import logging
import time

import requests

log = logging.getLogger(__name__)

RETRY_STATUSES = {429, 500, 502, 503, 504}


class ApiError(Exception):
    """Raised when a request fails for good."""


class ApiClient:
    def __init__(self, base_url, min_interval=0.25, max_retries=4,
                 timeout=30, session=None, sleep=time.sleep):
        self.base_url = base_url.rstrip("/")
        self.min_interval = min_interval
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", "TerpPlan/0.1 (student project)")
        self._sleep = sleep          # injectable so tests don't actually wait
        self._last_request = 0.0

    def _throttle(self):
        wait = self.min_interval - (time.monotonic() - self._last_request)
        if wait > 0:
            self._sleep(wait)
        self._last_request = time.monotonic()

    def get(self, endpoint, **params):
        """GET /<endpoint> and return parsed JSON."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        for attempt in range(self.max_retries + 1):
            if attempt > 0:
                backoff = 2 ** (attempt - 1)  # 1s, 2s, 4s, 8s
                log.warning("%s; retry %d/%d in %ds", error, attempt, self.max_retries, backoff)
                self._sleep(backoff)

            self._throttle()
            try:
                resp = self.session.get(url, params=params, timeout=self.timeout)
            except requests.RequestException as exc:
                error = exc
                continue
            if resp.status_code == 200:
                return resp.json()
            error = ApiError(f"{resp.status_code} from {url} {params}: {resp.text[:200]}")
            if resp.status_code not in RETRY_STATUSES:
                raise error

        raise ApiError(f"Giving up on {url} {params}") from error