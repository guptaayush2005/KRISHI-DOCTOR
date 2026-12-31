"""Thread-safe bounded sliding-window rate limiter with optional Redis multi-worker backend.

Fixes SEC-003:
- Prevents unbounded memory growth in _RATE_BUCKETS (TTL eviction + max bucket cap).
- Supports optional REDIS_URL for shared rate limiting across multiple workers/replicas.
- Keys on authenticated user identity when available, otherwise trusted client IP.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from collections import OrderedDict
from typing import Optional

from fastapi import Request

logger = logging.getLogger("krishi_doctor.rate_limit")

REDIS_URL = os.getenv("REDIS_URL", "").strip()
MAX_BUCKETS = int(os.getenv("RATE_LIMIT_MAX_BUCKETS", "5000"))

# Per-endpoint limits: (prefix_or_exact, is_prefix, bucket_name, max_requests, window_seconds)
RATE_LIMIT_RULES: list[tuple[str, bool, str, int, int]] = [
    ("/api/auth/", True, "auth", 30, 60),
    ("/api/experts/register", False, "ereg", 15, 60),
    ("/api/consultations/book", False, "book", 20, 60),
    ("/api/scan/unified", False, "scan_unified", 15, 60),
    ("/api/scan", False, "scan", 25, 60),
    ("/api/wave6a/scan", False, "scan_wave6a", 20, 60),
    ("/api/wave6b/scan", False, "scan_wave6b", 20, 60),
    ("/api/wave6c/scan", False, "scan_wave6c", 20, 60),
    ("/api/wave6d/scan", False, "scan_wave6d", 20, 60),
    ("/api/wave6e/scan", False, "scan_wave6e", 20, 60),
    ("/api/wave6f/scan", False, "scan_wave6f", 20, 60),
    ("/api/wave6g/scan", False, "scan_wave6g", 20, 60),
    ("/api/wave6h/scan", False, "scan_wave6h", 20, 60),
    ("/api/wave6i/scan", False, "scan_wave6i", 20, 60),
    ("/api/wave6j/scan", False, "scan_wave6j", 20, 60),
    ("/api/wave6k/scan", False, "scan_wave6k", 20, 60),
    ("/api/wave6l/scan", False, "scan_wave6l", 20, 60),
    ("/api/pests/scan", False, "scan_pest", 20, 60),
    ("/api/nutrients/scan", False, "scan_nutrient", 20, 60),
    ("/api/assistant/rag", False, "rag", 20, 60),
    ("/api/chat", False, "chat", 20, 60),
    ("/api/contact", False, "contact", 10, 60),
]


def extract_client_identity(request: Request) -> str:
    """Derive a stable rate-limit subject using user JWT sub (if safely parsed) or proxy IP."""
    auth_header = request.headers.get("authorization") or ""
    if auth_header.lower().startswith("bearer "):
        tok = auth_header[7:].strip()
        if tok:
            try:
                import jwt
                from .config import JWT_ALGORITHM, JWT_SECRET_KEY

                payload = jwt.decode(tok, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
                sub = payload.get("sub")
                if sub:
                    return f"u:{sub}"
            except Exception:
                pass

    # Prefer Render/Cloudflare proxy header first IP when present
    forwarded = request.headers.get("x-forwarded-for") or ""
    if forwarded:
        first_ip = forwarded.split(",")[0].strip()
        if first_ip:
            return f"ip:{first_ip[:64]}"
    host = request.client.host if request.client else "unknown"
    return f"ip:{host[:64]}"


class SlidingWindowRateLimiter:
    """Bounded in-memory sliding-window limiter with optional Redis shared store."""

    def __init__(self, max_buckets: int = MAX_BUCKETS, redis_url: str = REDIS_URL):
        self._max_buckets = max(100, int(max_buckets))
        self._lock = threading.Lock()
        self._buckets: OrderedDict[str, tuple[list[float], float]] = OrderedDict()
        self._last_gc = time.time()
        self._redis = None
        if redis_url:
            try:
                import redis  # type: ignore

                client = redis.from_url(redis_url, socket_timeout=1.5, socket_connect_timeout=1.5)
                client.ping()
                self._redis = client
                logger.info("Rate limiter using Redis backend.")
            except Exception as exc:
                logger.warning("Redis rate limiter unavailable, using bounded in-memory fallback: %s", type(exc).__name__)

    @property
    def backend_name(self) -> str:
        return "redis" if self._redis is not None else "bounded_memory"

    def _check_redis(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int]:
        assert self._redis is not None
        rkey = f"kd:rl:{key}"
        now_ms = int(time.time() * 1000)
        window_ms = window_seconds * 1000
        pipe = self._redis.pipeline()
        pipe.zremrangebyscore(rkey, 0, now_ms - window_ms)
        pipe.zcard(rkey)
        pipe.zadd(rkey, {str(now_ms): now_ms})
        pipe.expire(rkey, window_seconds + 5)
        results = pipe.execute()
        count = int(results[1])
        if count >= max_requests:
            return False, window_seconds
        return True, 0

    def _gc_locked(self, now: float):
        if now - self._last_gc < 60.0 and len(self._buckets) < self._max_buckets:
            return
        expired = [k for k, (_, exp) in self._buckets.items() if exp <= now]
        for k in expired:
            self._buckets.pop(k, None)
        while len(self._buckets) >= self._max_buckets:
            self._buckets.popitem(last=False)
        self._last_gc = now

    def check(self, key: str, max_requests: int, window_seconds: int = 60) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds)."""
        if self._redis is not None:
            try:
                return self._check_redis(key, max_requests, window_seconds)
            except Exception as exc:
                logger.warning("Redis rate-limit error, falling back to memory: %s", type(exc).__name__)

        now = time.time()
        cutoff = now - window_seconds
        with self._lock:
            self._gc_locked(now)
            prev_ts, _ = self._buckets.get(key, ([], now))
            fresh = [t for t in prev_ts if t >= cutoff]
            if len(fresh) >= max_requests:
                retry_after = max(1, int(window_seconds - (now - fresh[0])) + 1)
                self._buckets[key] = (fresh, now + window_seconds)
                self._buckets.move_to_end(key)
                return False, retry_after
            fresh.append(now)
            self._buckets[key] = (fresh, now + window_seconds)
            self._buckets.move_to_end(key)
            return True, 0

    def match_rule(self, path: str) -> Optional[tuple[str, int, int]]:
        for pattern, is_prefix, bucket, max_req, win_s in RATE_LIMIT_RULES:
            if (is_prefix and path.startswith(pattern)) or (not is_prefix and path == pattern):
                return bucket, max_req, win_s
        return None

    def reset_for_tests(self):
        with self._lock:
            self._buckets.clear()

    def bucket_count(self) -> int:
        with self._lock:
            return len(self._buckets)


rate_limiter = SlidingWindowRateLimiter()
