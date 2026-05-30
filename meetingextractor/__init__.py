"""meetingextractor: turn meeting transcripts into structured action items.

The API-backed extractor is imported lazily so the pure-logic utilities
(models, transcript parsing, rendering) can be used and tested without the
anthropic SDK installed.
"""
from .models import ActionItem, Decision, MeetingExtract, Priority
from .transcript import load_transcript, normalize_vtt
from .render import to_markdown, to_csv

__version__ = "1.0.0"
__all__ = [
    "ActionItem", "Decision", "MeetingExtract", "Priority",
    "extract_meeting", "load_transcript", "normalize_vtt",
    "to_markdown", "to_csv",
]


def __getattr__(name: str):
    # Lazy import: `from meetingextractor import extract_meeting` works, but we
    # only pull in the anthropic SDK when it's actually accessed.
    if name == "extract_meeting":
        from .extractor import extract_meeting
        return extract_meeting
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
