"""Benchmark reproduzível de latência de API e consumo de memória do Loqui Backend.

Uso:
    cd backend && ENV=test uv run python scripts/benchmark.py
"""

import resource
import statistics
import time
import uuid

from fastapi.testclient import TestClient

from app.main import app


def _measure(label: str, iterations: int, fn) -> dict:
    samples_ms: list[float] = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        fn()
        samples_ms.append((time.perf_counter() - t0) * 1000.0)
    samples_ms.sort()
    p50 = statistics.median(samples_ms)
    p95 = samples_ms[int(len(samples_ms) * 0.95) - 1]
    p99 = samples_ms[max(0, int(len(samples_ms) * 0.99) - 1)]
    print(f"{label:32s} | n={iterations:3d} | p50={p50:6.2f}ms | p95={p95:6.2f}ms | p99={p99:6.2f}ms")
    return {"label": label, "n": iterations, "p50_ms": round(p50, 2), "p95_ms": round(p95, 2), "p99_ms": round(p99, 2)}


def main() -> None:
    client = TestClient(app)
    suffix = uuid.uuid4().hex[:6]
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"bench_{suffix}",
            "displayName": "Bench",
            "email": f"bench_{suffix}@loqui.app",
            "password": "BenchPassword123",
        },
    )
    assert reg.status_code == 200
    headers = {"Authorization": f"Bearer {reg.json()['accessToken']}"}
    srv = client.post("/api/v1/servers", json={"name": "Bench Server"}, headers=headers).json()
    ch_id = srv["channels"][0]["id"]

    print("=== Loqui Backend Reproducible Benchmark ===")
    _measure("GET /health", 100, lambda: client.get("/health"))
    _measure("GET /ready", 100, lambda: client.get("/ready"))
    _measure("GET /api/v1/auth/me", 100, lambda: client.get("/api/v1/auth/me", headers=headers))
    _measure("GET /api/v1/servers (eager)", 100, lambda: client.get("/api/v1/servers", headers=headers))
    _measure(
        "POST /channels/{id}/messages",
        50,
        lambda: client.post(f"/api/v1/channels/{ch_id}/messages", json={"content": "benchmark msg"}, headers=headers),
    )
    _measure(
        "GET /channels/{id}/messages",
        100,
        lambda: client.get(f"/api/v1/channels/{ch_id}/messages?limit=50", headers=headers),
    )
    _measure(
        "POST /api/v1/auth/login (Argon2)",
        10,
        lambda: client.post(
            "/api/v1/auth/login",
            json={"identifier": f"bench_{suffix}", "password": "BenchPassword123"},
        ),
    )

    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    print(f"Peak RSS Memory: {rss_mb:.2f} MB")


if __name__ == "__main__":
    main()
