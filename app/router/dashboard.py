from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schema import CallRecord
from datetime import datetime
from uuid import uuid4

router = APIRouter(prefix="/api/dashboard")

# In-memory store for POC - swap with DB
STORE = {}

@router.post("/calls", response_model=CallRecord)
async def create_call(record: CallRecord):
    STORE[record.call_sid] = record.dict()
    return record

@router.get("/calls", response_model=List[CallRecord])
async def list_calls(limit: int = 100):
    items = list(STORE.values())[:limit]
    return items

@router.get("/calls/{call_sid}", response_model=CallRecord)
async def get_call(call_sid: str):
    rec = STORE.get(call_sid)
    if not rec:
        raise HTTPException(status_code=404, detail="Not found")
    return rec

@router.post("/calls/{call_sid}/update")
async def update_call(call_sid: str, payload: dict):
    rec = STORE.get(call_sid)
    if not rec:
        raise HTTPException(status_code=404, detail="Not found")
    rec.update(payload)
    STORE[call_sid] = rec
    return {"ok": True}
