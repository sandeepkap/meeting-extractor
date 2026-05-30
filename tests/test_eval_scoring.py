"""Tests for the eval scoring logic (no API needed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import date

from evals.run import score_case
from meetingextractor.models import ActionItem, MeetingExtract


def test_perfect_match_scores_full():
    truth = MeetingExtract(
        action_items=[ActionItem(description="Deploy the auth fix", owner="Sam")]
    )
    pred = MeetingExtract(
        action_items=[ActionItem(description="Deploy the auth fix", owner="Sam")]
    )
    s = score_case(pred, truth)
    assert s["item_recall"] == 1.0
    assert s["owner_acc"] == 1.0


def test_wrong_owner_counts_as_recall_but_not_owner():
    truth = MeetingExtract(
        action_items=[ActionItem(description="Run the load tests", owner="Sandeep")]
    )
    pred = MeetingExtract(
        action_items=[ActionItem(description="Run the load tests", owner="Sam")]
    )
    s = score_case(pred, truth)
    assert s["item_recall"] == 1.0
    assert s["owner_acc"] == 0.0


def test_missed_item_lowers_recall():
    truth = MeetingExtract(
        action_items=[
            ActionItem(description="Deploy auth fix", owner="Sam"),
            ActionItem(description="Update the status page copy", owner="Priya"),
        ]
    )
    pred = MeetingExtract(action_items=[ActionItem(description="Deploy auth fix", owner="Sam")])
    s = score_case(pred, truth)
    assert s["item_recall"] == 0.5


def test_empty_truth_is_full_score():
    s = score_case(MeetingExtract(), MeetingExtract())
    assert s["item_recall"] == 1.0
    assert s["owner_acc"] == 1.0
    assert s["decision_recall"] == 1.0
