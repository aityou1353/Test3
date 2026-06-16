from fastapi import FastAPI, HTTPException
import asyncio
import json
import httpx
from pathlib import Path

app = FastAPI(title="ChocoTube Plus")

CONFIG = Path("config/instances.json")

if CONFIG.exists():
    INSTANCES = json.loads(CONFIG.read_text(encoding="utf-8"))
else:
    INSTANCES = ["https://yewtu.be"]

async def fetch_instance(client, instance, endpoint):
    try:
        r = await client.get(f"{instance}/api/v1/{endpoint}", timeout=8)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

async def query(endpoint):
    async with httpx.AsyncClient(follow_redirects=True) as client:
        tasks = [asyncio.create_task(fetch_instance(client, i, endpoint)) for i in INSTANCES]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        for result in results:
            if isinstance(result, dict) or isinstance(result, list):
                return result
    return None

@app.get("/")
async def root():
    return {"status":"ok","service":"ChocoTube Plus"}

@app.get("/health")
async def health():
    return {"status":"healthy"}

@app.get("/api/search")
async def search(q:str):
    data = await query(f"search?q={q}")
    if not data:
        raise HTTPException(status_code=503, detail="No working Invidious instance")
    return data

@app.get("/api/video/{video_id}")
async def video(video_id:str):
    data = await query(f"videos/{video_id}")
    if not data:
        raise HTTPException(status_code=503, detail="Video lookup failed")
    return data
