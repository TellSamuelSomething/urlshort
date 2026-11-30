import os

import redis
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from .schemas import ShortenRequest, ShortenResponse, StatsResponse
from .store import LinkStore

app = FastAPI(title="urlshort", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

# Single shared client; redis-py is thread-safe and pools connections.
_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
    return _redis_client


def get_store(r=Depends(get_redis)) -> LinkStore:
    return LinkStore(r)


@app.get("/health")
def health():
    return {"status": "up"}


@app.post("/api/shorten", response_model=ShortenResponse, status_code=201)
def shorten(body: ShortenRequest, store: LinkStore = Depends(get_store)):
    code = store.create(str(body.url))
    return ShortenResponse(code=code, short_url=f"{BASE_URL}/{code}")


@app.get("/api/stats/{code}", response_model=StatsResponse)
def stats(code: str, store: LinkStore = Depends(get_store)):
    url = store.resolve(code)
    if url is None:
        raise HTTPException(status_code=404, detail="unknown code")
    return StatsResponse(code=code, url=url, clicks=store.clicks(code))


@app.get("/{code}")
def follow(code: str, store: LinkStore = Depends(get_store)):
    url = store.resolve(code)
    if url is None:
        raise HTTPException(status_code=404, detail="unknown code")
    store.record_click(code)
    return RedirectResponse(url, status_code=302)
