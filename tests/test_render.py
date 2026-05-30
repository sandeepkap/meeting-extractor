"""Tests for Markdown and CSV rendering (no API needed)."""
from datetime import date

from meetingextractor.models import ActionItem, Decision, MeetingExtract, Priority
from meetingextractor.render import to_csv, to_markdown


def _sample() -> MeetingExtract:
    return MeetingExtract(
        title="Launch Sync",
        meeting_date=date(2026, 5, 30),
        attendees=["Priya", "Sam", "Sandeep"],
        summary="Discussed the API migration and launch timing.",
        decisions=[Decision(description="Push launch to the 15th", rationale="buffer")],
        action_items=[
            ActionItem(
                description="Deploy token refresh fix",
                owner="Sam",
                due_date=date(2026, 6, 5),
                priority=Priority.HIGH,
            ),
            ActionItem(description="Update status page", owner="Priya", priority=Priority.LOW),
        ],
    )


def test_markdown_has_sections_and_owner():
    md = to_markdown(_sample())
    assert "# Launch Sync" in md
    assert "## Action Items" in md
    assert "**Sam**" in md
    assert "(high, 2026-06-05)" in md
    assert "Unassigned" not in md  # both items have owners


def test_markdown_unassigned_and_no_date():
    e = MeetingExtract(action_items=[ActionItem(description="do thing")])
    md = to_markdown(e)
    assert "Unassigned" in md
    assert "no date" in md


def test_csv_header_and_rows():
    csv_out = to_csv(_sample())
    lines = csv_out.strip().splitlines()
    assert lines[0] == "description,owner,due_date,priority"
    assert len(lines) == 3  # header + 2 items
    assert "Sam" in lines[1]
    assert "2026-06-05" in lines[1]


def test_csv_escapes_commas():
    e = MeetingExtract(
        action_items=[ActionItem(description="Buy milk, eggs, and bread", owner="A")]
    )
    csv_out = to_csv(e)
    assert '"Buy milk, eggs, and bread"' in csv_out
