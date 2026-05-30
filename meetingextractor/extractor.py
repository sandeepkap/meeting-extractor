"""Core extraction logic: transcript text -> validated MeetingExtract.

The model is asked for strict JSON matching our schema. We parse defensively
(stripping markdown fences) and let Pydantic validate, so a malformed field
fails loudly rather than silently corrupting downstream exports.
"""
from __future__ import annotations

import json
import os
from datetime import date
from typing import Optional

import anthropic

from .models import MeetingExtract

MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """You extract structured, actionable data from meeting transcripts.
Return ONLY a JSON object (no prose, no markdown fences) with this exact shape:
{
  "title": string | null,
  "meeting_date": "YYYY-MM-DD" | null,
  "attendees": [string, ...],
  "summary": string,
  "decisions": [{"description": string, "rationale": string | null}, ...],
  "action_items": [
    {
      "description": string,
      "owner": string | null,
      "due_date": "YYYY-MM-DD" | null,
      "priority": "high" | "medium" | "low"
    }, ...
  ]
}

Extraction rules:
- OWNER RESOLUTION: map first-person and second-person commitments to a real
  attendee name. "I'll handle X" said by Priya -> owner "Priya". "Can you take
  that, Sam?" -> owner "Sam". If genuinely unclear, owner is null. Use attendee
  names exactly as they appear in the transcript.
- DUE DATES: resolve relative phrasing against the meeting date provided to you.
  "by Friday", "end of next week", "in two days" -> a concrete YYYY-MM-DD. If no
  date is stated or implied, due_date is null. Never invent a date.
- PRIORITY: infer from urgency cues ("blocker", "ASAP", "critical" -> high;
  "when you get a chance", "nice to have" -> low). Default medium.
- SUMMARY: 2-4 sentences, neutral, no fluff.
- Only include action items that are real commitments, not hypotheticals.
"""


def _build_user_message(transcript: str, meeting_date: Optional[date]) -> str:
    date_line = (
        f"The meeting took place on {meeting_date.isoformat()}. "
        "Resolve all relative dates against this.\n\n"
        if meeting_date
        else "No meeting date was provided; leave relative dates as null.\n\n"
    )
    return f"{date_line}Transcript:\n\n{transcript}"


def extract_meeting(
    transcript: str,
    meeting_date: Optional[date] = None,
    api_key: Optional[str] = None,
    model: str = MODEL,
) -> MeetingExtract:
    """Extract structured content from a transcript string.

    Raises anthropic.APIError on transport failure, ValueError if the model
    returns unparseable JSON, pydantic.ValidationError on schema mismatch.
    """
    client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
    message = client.messages.create(
        model=model,
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": _build_user_message(transcript, meeting_date)}],
    )
    text = "".join(block.text for block in message.content if block.type == "text")
    cleaned = text.replace("```json", "").replace("```", "").strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Model did not return valid JSON: {exc}") from exc
    # If the model omitted the date but we know it, backfill for consistency.
    if meeting_date and not data.get("meeting_date"):
        data["meeting_date"] = meeting_date.isoformat()
    return MeetingExtract.model_validate(data)
