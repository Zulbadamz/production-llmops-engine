from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from redis.asyncio import Redis
from src.config import REDIS_URL
from src.cache.semantic_cache import SemanticCache
from src.agent.backend import chat
@asynccontextmanager
async def lifespan(app):
    r=Redis.from_url(REDIS_URL,decode_responses=True); app.state.redis=r; app.state.cache=SemanticCache(r); await app.state.cache.initialize()
    yield
    await r.aclose()
app=FastAPI(lifespan=lifespan)
class Request(BaseModel):
    message:str=Field(min_length=1,max_length=2000)
    session_id:str=Field(min_length=1,max_length=128)
    force_refresh:bool=False
@app.get('/health')
async def health():
    try: return {'redis':bool(await app.state.redis.ping())}
    except Exception: raise HTTPException(503,'Redis unavailable')
@app.post('/api/chat')
async def endpoint(req:Request):
    try: return await chat(app.state.cache,**req.model_dump())
    except Exception: raise HTTPException(503,'Chat unavailable; check server configuration')
