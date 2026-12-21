# CivicGate: clarify an unbounded award search

Run this development demo from the personal checkout with the `dev` dependencies installed.
PowerShell:

```powershell
.\.venv\Scripts\python.exe -B .\tests\mcp\agency_clarification_demo.py
```

1. CivicGate receives an award search with dates and a limit but no scope filter.
2. Its gateway records `REVIEW_REQUIRED / QUERY_TOO_BROAD`. No adapter call occurs.
3. LangGraph asks for an awarding agency in plain language. Select the only agency in this demo: `Fixture Agency`.
4. The demo sends a new request with the named agency, original dates, and original limit.
   CivicGate decides again, logs a new request ID, and dispatches once to its synthetic backend.

To show that the proposal must not silently change the agency the analyst supplied, add
`--simulate-agency-mismatch` and type `Fixture Agency`. The gateway returns
`NAME_LITERAL_PROPOSAL_MISMATCH`; zero adapter entries occur. Blank input cancels.
If you paste the prompt back or enter an agency outside the fixture, the demo asks again
without sending another gateway request or calling the adapter. Outer spaces and case
do not matter. This is a fixture-only selection check, not a federal agency registry
or a change to gateway policy.

The fixed fixture does not represent a live search or prove backend filtering. The demo does
not display its record if that record is outside the analyst's requested agency.

The pause is not human authorization, and does not override the initial policy decision.
One synthetic READ channel, one in-memory graph, no API keys, models, or live USAspending.
The fixture writes audit and adapter entries to a temporary directory for each run;
the terminal presents the two gateway request IDs and call counts before cleanup.

Tests: `python -B -m pytest -q tests/mcp/test_agency_clarification_demo.py`.
