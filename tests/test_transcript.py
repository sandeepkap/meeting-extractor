"""Tests for transcript loading and VTT normalization (no API needed)."""
from pathlib import Path

import pytest

from meetingextractor.transcript import load_transcript, normalize_vtt


def test_vtt_strips_timestamps_and_cue_numbers():
    raw = (
        "WEBVTT\n\n1\n00:00:01.000 --> 00:00:06.000\n"
        "Priya: Hello everyone.\n\n2\n00:00:06.000 --> 00:00:10.000\nSam: Hi.\n"
    )
    out = normalize_vtt(raw)
    assert "WEBVTT" not in out
    assert "-->" not in out
    assert "00:00:01" not in out
    assert "Priya: Hello everyone." in out
    assert "Sam: Hi." in out


def test_vtt_drops_note_blocks():
    raw = "WEBVTT\n\nNOTE this is a comment\n\n1\n00:00:01.000 --> 00:00:02.000\nA: hi\n"
    out = normalize_vtt(raw)
    assert "comment" not in out
    assert "A: hi" in out


def test_load_txt(tmp_path: Path):
    f = tmp_path / "notes.txt"
    f.write_text("  Some plain notes.  ")
    assert load_transcript(f) == "Some plain notes."


def test_load_rejects_unknown_extension(tmp_path: Path):
    f = tmp_path / "data.pdf"
    f.write_text("x")
    with pytest.raises(ValueError):
        load_transcript(f)


def test_load_missing_file():
    with pytest.raises(FileNotFoundError):
        load_transcript("/nonexistent/path.txt")
