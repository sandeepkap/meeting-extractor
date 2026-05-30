"""Typed, validated data models for extracted meeting content."""
from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ActionItem(BaseModel):
    """A single action item with resolved owner and due date."""

    description: str = Field(..., description="What needs to be done")
    owner: Optional[str] = Field(
        None, description="Resolved attendee name, or None if unassigned"
    )
    due_date: Optional[date] = Field(
        None, description="ISO date resolved from relative phrasing, if any"
    )
    priority: Priority = Priority.MEDIUM


class Decision(BaseModel):
    """A decision reached during the meeting."""

    description: str
    rationale: Optional[str] = None


class MeetingExtract(BaseModel):
    """The complete structured result for one meeting."""

    title: Optional[str] = None
    meeting_date: Optional[date] = None
    attendees: list[str] = Field(default_factory=list)
    summary: str = ""
    decisions: list[Decision] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)
