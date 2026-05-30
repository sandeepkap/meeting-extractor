# Meeting Action-Item Extractor

Turn a meeting transcript into a clean summary, the decisions that were made, and **action items with a resolved owner, due date, and priority** — then export to Markdown, JSON, or CSV. Built in Python, usable as a CLI or a FastAPI service, and measured by an eval harness instead of vibes.

```bash
$ meetingextractor samples/standup.vtt --date 2026-05-30 --format md
```
```markdown
# Launch Standup
**Date:** 2026-05-30  **Attendees:** Priya, Sam, Sandeep

## Summary
Team reviewed the API migration. The auth token refresh is the launch blocker;
the public launch was moved to the 15th for buffer.

## Decisions
- Push the public launch to the 15th — give the team buffer

## Action Items
- [ ] **Sam** (high, 2026-06-05): Deploy the token refresh fix
- [ ] **Sandeep** (medium, no date): Run load tests and write up results
- [ ] **Priya** (low, no date): Update the status page copy
```

## Why this is more than a wrapper

The hard part of this problem isn't summarizing — it's turning loose conversation into something a project tracker can ingest. Three pieces do that:

- **Owner resolution.** "I'll handle that" / "can you take it, Sam?" / "I'll run the tests" get mapped to actual attendee names, not left as pronouns. An action item with no clear owner is marked unassigned rather than guessed.
- **Relative date resolution.** "by Friday", "early next week", "in two days" become concrete ISO dates, resolved against the meeting date you pass in. Nothing is invented — no stated date means `due_date: null`.
- **Typed, validated output.** Every result is a Pydantic model, so a malformed field fails loudly instead of silently corrupting a CSV you import into Jira.

## Install

```bash
pip install -e .            # or: pip install -e ".[dev]" for tests
export ANTHROPIC_API_KEY=sk-ant-...
```

Python 3.10+.

## Use it

**CLI** — accepts `.txt`, `.md`, or `.vtt` (Zoom/Teams/Meet caption exports):

```bash
meetingextractor transcript.vtt --date 2026-05-30 --format md
meetingextractor notes.txt --format csv -o action_items.csv
meetingextractor notes.txt --format json
```

**HTTP service** — for wiring into other tools:

```bash
uvicorn meetingextractor.api:app --reload
curl -s localhost:8000/extract -H 'Content-Type: application/json' \
  -d '{"transcript": "...", "meeting_date": "2026-05-30"}' | jq
```

**Library:**

```python
from meetingextractor import extract_meeting, load_transcript, to_csv
from datetime import date

text = load_transcript("standup.vtt")
result = extract_meeting(text, meeting_date=date(2026, 5, 30))
print(to_csv(result))
```

## Evaluation

`.vtt`/`.txt` transcripts paired with a hand-labeled `.json` ground truth live in `evals/cases/`. The harness reports, per case and as a mean:

- **action-item recall** — fraction of expected items the model found (fuzzy description match)
- **owner accuracy** — of matched items, fraction assigned to the correct person
- **decision recall** — fraction of expected decisions found

```bash
ANTHROPIC_API_KEY=... python -m evals.run
```
```
standup.vtt              item-recall   100%  owner-acc   100%  decision-recall  100%
------------------------------------------------------------------------
MEAN                     item-recall 100.0%  owner-acc 100.0%  decision-recall 100.0%   (n=1)
```

Add cases by dropping `<name>.vtt` (or `.txt`), `<name>.json`, and an optional `<name>.date` sidecar into `evals/cases/`.

## Testing

```bash
pytest
```

Unit tests cover VTT normalization, transcript loading and error cases, Markdown/CSV rendering (including comma escaping and unassigned/no-date items), and the eval scoring logic — all without needing an API key.

## Design notes

- **Lazy SDK import.** The pure-logic utilities (parsing, rendering, models) import with zero third-party requirements; the `anthropic` client is only pulled in when `extract_meeting` is actually called. That keeps the testable core decoupled from the network layer.
- **Defensive parsing.** The model is told to return bare JSON; the extractor strips stray markdown fences and validates against the Pydantic schema, so bad output is a clear error, not a silent corruption.
- **VTT-aware.** Caption exports carry cue numbers and timestamps that add noise and cost tokens; they're stripped before the transcript reaches the model.

## License

MIT
