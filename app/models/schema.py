# schema.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CallRecord(BaseModel):
    call_sid: str
    caller: str
    callee: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration_seconds: Optional[int] = 0
    transcript: Optional[str] = ""
    language: Optional[str] = "en"
    percent_complete: Optional[int] = 0
    status: Optional[str] = "ringing"  # ringing, in_progress, completed
    sentiment: Optional[str] = None
