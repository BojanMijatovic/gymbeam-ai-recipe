"""Polite fetcher for the brand's website (S02 §1).

- robots.txt is checked per host; disallowed URLs are not fetched.
- ≤ 1 request/second per host, generic User-Agent, bounded retries on 5xx/timeouts.
- A bot-protection challenge marks the source UNAVAILABLE — it is never bypassed.
- instagram.com is refused outright (D15).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx

BLOCKED_HOSTS = ("instagram.com",)
CHALLENGE_MARKERS = ("cf-challenge", "captcha", "challenge-platform", "Just a moment...")


class FetchRefused(RuntimeError):
    pass


@dataclass
class FetchResult:
    url: str
    status: int | None
    content: bytes
    content_type: str
    unavailable_reason: str | None = None

    @property
    def ok(self) -> bool:
        return self.unavailable_reason is None and self.status is not None and self.status < 400

    @property
    def text(self) -> str:
        return self.content.decode("utf-8", errors="replace")


class Fetcher:
    def __init__(self, user_agent: str, min_interval_s: float = 1.0, timeout_s: float = 20, retries: int = 2):
        self.user_agent = user_agent
        self.min_interval_s = min_interval_s
        self.retries = retries
        self.client = httpx.Client(headers={"User-Agent": user_agent}, follow_redirects=True, timeout=timeout_s)
        self._robots: dict[str, RobotFileParser] = {}
        self._last: dict[str, float] = {}

    def close(self) -> None:
        self.client.close()

    def _host(self, url: str) -> str:
        return (urlparse(url).hostname or "").lower()

    def _wait(self, host: str) -> None:
        delta = time.monotonic() - self._last.get(host, 0.0)
        if delta < self.min_interval_s:
            time.sleep(self.min_interval_s - delta)
        self._last[host] = time.monotonic()

    def allowed(self, url: str) -> bool:
        host = self._host(url)
        if any(host == b or host.endswith("." + b) for b in BLOCKED_HOSTS):
            return False
        if host not in self._robots:
            rp = RobotFileParser()
            scheme = urlparse(url).scheme or "https"
            try:
                self._wait(host)
                resp = self.client.get(f"{scheme}://{host}/robots.txt")
                rp.parse(resp.text.splitlines() if resp.status_code < 400 else [])
            except httpx.HTTPError:
                rp.parse([])  # no robots.txt reachable → default allow (standard behaviour)
            self._robots[host] = rp
        return self._robots[host].can_fetch(self.user_agent, url)

    def get(self, url: str) -> FetchResult:
        host = self._host(url)
        if any(host == b or host.endswith("." + b) for b in BLOCKED_HOSTS):
            raise FetchRefused(f"{host} is never fetched by the recipe (robots.txt disallows all agents; D15)")
        if not self.allowed(url):
            return FetchResult(url, None, b"", "", unavailable_reason="disallowed by robots.txt")
        last_exc: Exception | None = None
        for attempt in range(self.retries + 1):
            self._wait(host)
            try:
                resp = self.client.get(url)
            except httpx.HTTPError as exc:
                last_exc = exc
                time.sleep(2 ** attempt)
                continue
            if resp.status_code >= 500 and attempt < self.retries:
                time.sleep(2 ** attempt)
                continue
            ctype = resp.headers.get("content-type", "")
            body = resp.content
            if resp.status_code == 202 or not body:
                return FetchResult(url, resp.status_code, body, ctype,
                                   unavailable_reason="empty/deferred response (likely bot protection) — not bypassed")
            if resp.status_code in (403, 429, 503) or (
                "text/html" in ctype and len(body) < 50_000
                and any(m.lower() in body[:50_000].decode("utf-8", "replace").lower() for m in CHALLENGE_MARKERS)
            ):
                return FetchResult(url, resp.status_code, body, ctype,
                                   unavailable_reason="bot protection / access refused — not bypassed")
            return FetchResult(url, resp.status_code, body, ctype)
        return FetchResult(url, None, b"", "", unavailable_reason=f"network error: {last_exc!r}")
