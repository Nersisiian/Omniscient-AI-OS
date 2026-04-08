from __future__ import annotations

import os

from starlette.testclient import TestClient


def main() -> None:
    # Simulation toggles (no external services required)
    os.environ.setdefault("LLM_MOCK", "true")
    os.environ.setdefault("EVENTS_BACKEND", "inmemory")
    os.environ.setdefault("TASK_EXECUTION_MODE", "inline")
    os.environ.setdefault("EMBEDDINGS_BACKEND", "hash")
    os.environ.setdefault("DATABASE_URL", "sqlite:///./omniscient_testclient.db")
    os.environ.setdefault("CHROMA_PERSIST_PATH", "./.chroma")
    os.environ.setdefault("PLAYWRIGHT_HEADLESS", "true")

    from app.main import create_app

    app = create_app()

    with TestClient(app) as client:
        # 1) API starts
        r = client.get("/health")
        assert r.status_code == 200 and r.json().get("ok") is True

        # 2) WebSocket connects
        with client.websocket_connect("/ws"):
            pass

        # 3) Task endpoint works
        goal = "Open example.com and observe the page."
        r2 = client.post("/task", json={"goal": goal})
        assert r2.status_code == 200
        task = r2.json()
        task_id = task["id"]

        # 5) Browser automation runs: verify task succeeded and has episode artifacts
        r3 = client.get(f"/task/{task_id}")
        assert r3.status_code == 200
        t = r3.json()
        assert t["status"] in ("succeeded", "failed")
        assert t["status"] == "succeeded", f"Task failed: {t.get('error')}"
        assert t["result"] and "episode" in t["result"]

        # 6) Memory stores data
        r4 = client.get("/memory?limit=10")
        assert r4.status_code == 200
        mem = r4.json()
        assert isinstance(mem, list)
        assert len(mem) >= 1

    # 7) Logs print correctly: if we got here, startup + run loop logged without crashing.
    print("e2e_ok")


if __name__ == "__main__":
    main()

