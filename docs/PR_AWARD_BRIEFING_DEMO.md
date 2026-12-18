# Puerto Rico award briefing: 60-second CivicGate demo

**Scenario:** An analyst needs a copy-ready row for tomorrow's briefing, not a spending total or a contractor recommendation. This demo uses one local MCP stdio client and synthetic award data.

## Run from the personal repo root

With the dev dependencies installed (`python -m pip install -e ".[dev]"`), use this in PowerShell. No credentials, model calls, or live USAspending requests are needed.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -s tests/mcp/test_pr_award_briefing_demo.py::test_pr_award_briefing_row_over_synthetic_stdio
```

## Walkthrough

| Time | Say or show |
| --- | --- |
| 0-15 s | **Analyst:** "For a briefing, list up to five contract awards with Puerto Rico as place of performance from January 1 through February 1, 2025." |
| 15-30 s | **CivicGate:** `REVIEW_REQUIRED` before dispatch. Counter: **0**. The deterministic check could not resolve the request wording. **Suggested rewrite:** "List public federal contract awards in Puerto Rico." Keep the original structured dates, place of performance, and five-record limit. The suggestion is demo narration, not a generated CivicGate response. |
| 30-50 s | **Submit the rewrite as a new request.** Counter: **1** synthetic adapter entry. `PERMIT` and `RESULT_VERIFIED`. Show the returned briefing row below. |
| 50-60 s | **Close:** "This is the reported amount for one award returned by the search. It is not total agency spending in Puerto Rico." |

| Award ID | Reported award amount (USD) | Evidence source |
| --- | ---: | --- |
| FIXTURE-1 | 123.45 | SYNTHETIC_TEST_FIXTURE |

The counter comes from the fixture's adapter ledger. It does not count internet calls. The first hold is not resumed or overridden; the second request gets its own policy decision. Not all `REVIEW_REQUIRED` outcomes have zero entries: clarification can also be returned after a permitted read. No policy change, production deployment, or live evaluation is part of this demo.
