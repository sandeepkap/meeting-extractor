"""Minimal FastAPI service exposing the extractor over HTTP.

Run:  uvicorn meetingextractor.api:app --reload
Then: POST /extract  {"transcript": "...", "meeting_date": "2026-05-30"}
"""
from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .extractor import extract_meeting
from .models import MeetingExtract

app = FastAPI(title="Meeting Action-Item Extractor", version="1.0.0")


class ExtractRequest(BaseModel):
    transcript: str
    meeting_date: Optional[date] = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/extract", response_model=MeetingExtract)
def extract(req: ExtractRequest) -> MeetingExtract:
    if not req.transcript.strip():
        raise HTTPException(status_code=400, detail="transcript is empty")
    try:
        return extract_meeting(req.transcript, meeting_date=req.meeting_date)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
