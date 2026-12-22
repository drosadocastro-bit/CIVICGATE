# Puerto Rico contract briefing: where the work happens

**Offline synthetic exercise.** The analyst asks for public federal contract awards
whose primary place of performance is Puerto Rico, for the fixed January 1 to
February 1, 2025 fixture date range. The local CLI asks the analyst to choose the interpretation before calling the
existing READ tool; it does not claim that the live model automatically
disambiguates the phrase "in Puerto Rico."

| Supplied fixture | Recipient address | Primary place of performance | Reported award amount | Briefing disposition |
| --- | --- | --- | ---: | --- |
| GEO-PR | FL | PR | $120.00 | Include |
| GEO-FL | PR | FL | $80.50 | Exclude |
| GEO-UNKNOWN | PR | Unknown | $49.50 | Performance unknown; do not treat as outside PR |

Run the interactive walkthrough from a development installation:

```console
python tests/mcp/pr_award_geography_demo.py
```

The CLI starts with “¿Qué contratos hay en Puerto Rico?” and asks
“¿Dónde se hace el trabajo o dónde está registrado el contratista?” before
starting MCP. Choose 1 for the only supported route. Choose 2 to see the explicit
limit: no contractor-address search, no substitute filter, and zero backend
calls. Blank input cancels; invalid answers never select a filter.

Expected results and separate gateway checks:

1. The CLI clarifies before invoking MCP (zero adapter entries). A separate regression confirms the gateway also holds an unscoped request before dispatch.
2. The analyst supplies the location interpretation. A new request with
   `state_code=PR` is permitted. The test observes one adapter entry and
   confirms that its mock HTTP request filters by place of performance.
3. Report the one matching award and its **reported award amount**, not a payment
   or a total for Puerto Rico. The excluded and unknown examples come from the
   separately supplied fixture packet, not from the filtered response.
4. In a negative control, a mock backend returns all rows despite the correct
   filter. The existing gateway verifies the response structurally. The demo's
   separate packet cross-check rejects the briefing claim. Production search
   results do not include the geography fields needed for that cross-check.

From an existing development installation:

```console
python -m pytest -q -s tests/mcp/test_pr_award_geography.py
```

No live credentials, backend data, model calls, or WRITE operations.
