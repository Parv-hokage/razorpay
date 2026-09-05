"""
FLIPKART/server.py - FastAPI HTTP Server for Flipkart Shopkeeper.
Exposes Flipkart's AI seller agent at http://127.0.0.1:8002/
"""
import sys
from pathlib import Path
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

# Ensure repository root is on sys.path
root_dir = Path(__file__).parent.parent.resolve()
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from FLIPKART.flipkart import FlipkartShopkeeper

app = FastAPI(title="Flipkart Seller AI Agent API")
flipkart_shopkeeper = FlipkartShopkeeper()


@app.get("/health")
def health():
    return {"status": "ok", "seller": "Flipkart", "port": 8002}


from fastapi.concurrency import run_in_threadpool

@app.post("/")
async def handle_post(request: Request):
    """
    Main communication endpoint conforming to Endpoint.post(payload).
    Receives JSON or string payload and passes to flipkart_shopkeeper.receive().
    """
    try:
        payload = await request.json()
    except Exception:
        body_bytes = await request.body()
        payload = body_bytes.decode("utf-8")

    result = await run_in_threadpool(flipkart_shopkeeper.receive, payload)
    return JSONResponse(content=result)


def start_server(port: int = 8002):
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    start_server()
