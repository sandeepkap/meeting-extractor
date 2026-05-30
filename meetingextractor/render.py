"""Render a MeetingExtract to Markdown or CSV for downstream tools."""
from __future__ import annotations

import csv
import io

from .models import MeetingExtract


def to_markdown(extract: MeetingExtract) -> str:
    """Human-readable Markdown summary suitable for pasting into notes/docs."""
    lines: list[str] = []
    title = extract.title or "Meeting Notes"
    lines.append(f"# {title}")
    meta = []
    if extract.meeting_date:
        meta.append(f"**Date:** {extract.meeting_date.isoformat()}")
    if extract.attendees:
        meta.append(f"**Attendees:** {', '.join(extract.attendees)}")
    if meta:
        lines.append("  ".join(meta))
    if extract.summary:
        lines.append("\n## Summary\n")
        lines.append(extract.summary)
    if extract.decisions:
        lines.append("\n## Decisions\n")
        for d in extract.decisions:
            suffix = f" — {d.rationale}" if d.rationale else ""
            lines.append(f"- {d.description}{suffix}")
    if extract.action_items:
        lines.append("\n## Action Items\n")
        for a in extract.action_items:
            owner = a.owner or "Unassigned"
            due = a.due_date.isoformat() if a.due_date else "no date"
            lines.append(f"- [ ] **{owner}** ({a.priority.value}, {due}): {a.description}")
    return "\n".join(lines) + "\n"


def to_csv(extract: MeetingExtract) -> str:
    """Action items as CSV — drops cleanly into Jira/Linear/Asana imports."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["description", "owner", "due_date", "priority"])
    for a in extract.action_items:
        writer.writerow(
            [
                a.description,
                a.owner or "",
                a.due_date.isoformat() if a.due_date else "",
                a.priority.value,
            ]
        )
    return buf.getvalue()
