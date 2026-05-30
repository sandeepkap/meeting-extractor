"""Evaluate extraction quality against labeled transcripts.

Each case in evals/cases/ is a pair:
    <name>.txt   - the transcript (with .date sidecar optional: <name>.date)
    <name>.json  - the expected MeetingExtract (ground truth)

We report:
  - action-item recall: fraction of expected items matched (fuzzy description)
  - owner accuracy: of matched items, fraction with correct owner
  - decision recall: fraction of expected decisions matched

Run:  ANTHROPIC_API_KEY=... python -m evals.run
"""
from __future__ import annotations

import json
import sys
from datetime import date, datetime
from difflib import SequenceMatcher
from pathlib import Path

from meetingextractor import extract_meeting, load_transcript
from meetingextractor.models import MeetingExtract

CASES = Path(__file__).parent / "cases"
MATCH_THRESHOLD = 0.6  # description similarity to count as the same item


def _similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio()


def _best_match(target: str, candidates: list[str]) -> tuple[int, float]:
    best_i, best_score = -1, 0.0
    for i, c in enumerate(candidates):
        s = _similar(target, c)
        if s > best_score:
            best_i, best_score = i, s
    return best_i, best_score


def score_case(pred: MeetingExtract, truth: MeetingExtract) -> dict[str, float]:
    pred_descs = [a.description for a in pred.action_items]
    matched, owner_correct = 0, 0
    for exp in truth.action_items:
        i, s = _best_match(exp.description, pred_descs)
        if s >= MATCH_THRESHOLD:
            matched += 1
            if (pred.action_items[i].owner or "").lower() == (exp.owner or "").lower():
                owner_correct += 1
    item_recall = matched / len(truth.action_items) if truth.action_items else 1.0
    owner_acc = owner_correct / matched if matched else (1.0 if not truth.action_items else 0.0)

    pred_dec = [d.description for d in pred.decisions]
    dec_matched = sum(
        1 for d in truth.decisions if _best_match(d.description, pred_dec)[1] >= MATCH_THRESHOLD
    )
    dec_recall = dec_matched / len(truth.decisions) if truth.decisions else 1.0
    return {"item_recall": item_recall, "owner_acc": owner_acc, "decision_recall": dec_recall}


def _load_date(stem: str) -> date | None:
    sidecar = CASES / f"{stem}.date"
    if sidecar.exists():
        return datetime.strptime(sidecar.read_text().strip(), "%Y-%m-%d").date()
    return None


def main() -> int:
    transcripts = sorted(CASES.glob("*.txt")) + sorted(CASES.glob("*.vtt"))
    if not transcripts:
        print("No eval cases. Add <name>.txt + <name>.json pairs to evals/cases/.")
        return 0

    totals = {"item_recall": 0.0, "owner_acc": 0.0, "decision_recall": 0.0}
    n = 0
    for tpath in transcripts:
        truth_path = CASES / f"{tpath.stem}.json"
        if not truth_path.exists():
            print(f"skip {tpath.name}: no {tpath.stem}.json")
            continue
        truth = MeetingExtract.model_validate_json(truth_path.read_text())
        transcript = load_transcript(tpath)
        pred = extract_meeting(transcript, meeting_date=_load_date(tpath.stem))
        s = score_case(pred, truth)
        for k in totals:
            totals[k] += s[k]
        n += 1
        print(
            f"{tpath.name:24} item-recall {s['item_recall']*100:5.0f}%  "
            f"owner-acc {s['owner_acc']*100:5.0f}%  decision-recall {s['decision_recall']*100:5.0f}%"
        )

    if n:
        print("-" * 72)
        print(
            f"{'MEAN':24} item-recall {totals['item_recall']/n*100:5.1f}%  "
            f"owner-acc {totals['owner_acc']/n*100:5.1f}%  "
            f"decision-recall {totals['decision_recall']/n*100:5.1f}%   (n={n})"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
