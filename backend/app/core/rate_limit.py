"""Rate limiter distribuído com suporte a Redis e fallback seguro em memória.

Política de resiliência:
- Se REDIS_URL estiver configurado, usa janela deslizante atômica via Sorted Set no Redis.
- Se o Redis estiver indisponível, NUNCA desativa silenciosamente a proteção:
  - Com RATE_LIMIT_FAIL_CLOSED=true: rejeita a operação com 503 Service Unavailable.
  - Com RATE_LIMIT_FAIL_CLOSED=false (padrão): registra alerta crítico e aplica o limiter local estrito.
"""

import logging
import threading
import time
import uuid
from collections import defaultdict, deque

from fastapi import HTTPException, status

from app.core.config import settings

try:
    import redis as redis_lib
except ImportError:  # pragma: no cover
    redis_lib = None


class RateLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()
        self._redis_client = None
        self._redis_url_cached: str | None = None

    def _get_redis(self):
        if not settings.REDIS_URL or redis_lib is None:
            return None
        if self._redis_client is None or self._redis_url_cached != settings.REDIS_URL:
            self._redis_client = redis_lib.Redis.from_url(
                settings.REDIS_URL,
                socket_connect_timeout=1.0,
                socket_timeout=1.0,
                decode_responses=True,
            )
            self._redis_url_cached = settings.REDIS_URL
        return self._redis_client

    def clear(self) -> None:
        with self._lock:
            self._hits.clear()

    def ping_redis(self) -> bool | None:
        """Retorna True/False se REDIS_URL estiver configurado, ou None se não estiver em uso."""
        client = self._get_redis()
        if client is None:
            return None
        try:
            return bool(client.ping())
        except Exception:
            return False

    def _check_memory(self, key: str, max_attempts: int, window_seconds: int) -> None:
        now = time.monotonic()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] > window_seconds:
                hits.popleft()
            if len(hits) >= max_attempts:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Muitas tentativas. Aguarde um minuto e tente novamente.",
                )
            hits.append(now)

    def _check_redis(self, client, key: str, max_attempts: int, window_seconds: int) -> None:
        now = time.time()
        window_start = now - window_seconds
        redis_key = f"loqui:rl:{key}"
        member = f"{now}:{uuid.uuid4().hex[:8]}"

        pipe = client.pipeline(transaction=True)
        pipe.zremrangebyscore(redis_key, 0, window_start)
        pipe.zcard(redis_key)
        pipe.zadd(redis_key, {member: now})
        pipe.expire(redis_key, window_seconds + 5)
        results = pipe.execute()
        current_count = int(results[1])

        if current_count >= max_attempts:
            client.zrem(redis_key, member)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Muitas tentativas. Aguarde um minuto e tente novamente.",
            )

    def check(self, key: str, max_attempts: int, window_seconds: int) -> None:
        if not settings.RATE_LIMIT_ENABLED:
            return

        client = self._get_redis()
        if client is not None:
            try:
                self._check_redis(client, key, max_attempts, window_seconds)
                return
            except HTTPException:
                raise
            except Exception as exc:
                logging.critical(
                    "[LOQUI RATE_LIMIT] Redis indisponível (%s). Aplicando política de segurança.",
                    type(exc).__name__,
                )
                if settings.RATE_LIMIT_FAIL_CLOSED:
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Serviço de proteção temporariamente indisponível. Tente novamente.",
                    ) from exc
                # Fallback seguro: nunca desativa a proteção; aplica limiter local
                self._check_memory(key, max_attempts, window_seconds)
                return

        self._check_memory(key, max_attempts, window_seconds)


rate_limiter = RateLimiter()
