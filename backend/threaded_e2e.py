from __future__ import annotations

import asyncio
import os
import threading
import time

import httpx
import uvicorn
import websockets


def run_server(stop_flag: dict) -> None:
    from app.main import create_app

    app = create_app()
    config = uvicorn.Config(app, host="127.0.0.1", port=8006, log_level="info")
    server = uvicorn.Server(config)
    stop_flag["server"] = server
    server.run()


async def main_async() -> None:
    # Simulation toggles (no external services required)
    os.environ["LLM_MOCK"] = "true"
    os.environ["EVENTS_BACKEND"] = "inmemory"
    os.environ["TASK_EXECUTION_MODE"] = "inline"
    os.environ["EMBEDDINGS_BACKEND"] = "hash"
    os.environ["DATABASE_URL"] = "sqlite:///./omniscient_threaded.db"
    os.environ["CHROMA_PERSIST_PATH"] = "./.chroma"
    os.environ["PLAYWRIGHT_HEADLESS"] = "true"

    stop_flag: dict = {}
    t = threading.Thread(target=run_server, args=(stop_flag,), daemon=True)
    t.start()

    # Wait for server to boot
    deadline = time.time() + 20
    while time.time() < deadline:
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get("http://127.0.0.1:8006/health", timeout=1.0)
                if r.status_code == 200:
                    break
        except Exception:
            await asyncio.sleep(0.2)
    else:
        raise RuntimeError("API failed to start")

    # 1) API starts
    timeout = httpx.Timeout(60.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        r = await client.get("http://127.0.0.1:8006/health")
        assert r.json()["ok"] is True

    # 2) WebSocket connects
    ws = await websockets.connect("ws://127.0.0.1:8006/ws")
    try:
        await ws.send("ping")

        # 3) Task endpoint works
        async with httpx.AsyncClient(timeout=timeout) as client:
            r2 = await client.post("http://127.0.0.1:8006/task", json={"goal": "Open example.com and observe the page."})
            assert r2.status_code == 200
            task_id = r2.json()["id"]

        # 4) Agent executes a sample task + 5) browser automation runs
        # Receive a couple of events
        got = []
        for _ in range(5):
            try:
                msg = await asyncio.wait_for(ws.recv(), timeout=5)
                got.append(msg)
                if "task.done" in msg:
                    break
            except asyncio.TimeoutError:
                break
        assert len(got) >= 1, "No websocket events received"

        # 6) Memory stores data
        async with httpx.AsyncClient(timeout=timeout) as client:
            # Poll until task completes (inline run may take time due to Playwright)
            deadline = time.time() + 90
            status = None
            last = None
            while time.time() < deadline:
                r3 = await client.get(f"http://127.0.0.1:8006/task/{task_id}")
                r3.raise_for_status()
                last = r3.json()
                status = last.get("status")
                if status in ("succeeded", "failed"):
                    break
                await asyncio.sleep(0.5)
            assert status == "succeeded", f"Task did not succeed: {last}"

            r4 = await client.get("http://127.0.0.1:8006/memory?limit=10")
            mem = r4.json()
            assert isinstance(mem, list) and len(mem) >= 1

        # 7) Logs print correctly: uvicorn ran, orchestrator finished without crashing.
        print("threaded_e2e_ok")
    finally:
        await ws.close()
        server: uvicorn.Server | None = stop_flag.get("server")
        if server is not None:
            server.should_exit = True


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()

