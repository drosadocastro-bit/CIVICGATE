"""Reproduce the Puerto Rico award briefing over synthetic MCP stdio."""

from pathlib import Path

from test_a2_stdio import SEARCH, _records, synthetic_stdio


async def test_pr_award_briefing_row_over_synthetic_stdio(tmp_path: Path) -> None:
    """Render one copy-ready row from the verified MCP response, not raw fixtures."""
    async with synthetic_stdio(tmp_path) as (session, _audit, backend):
        query = {**SEARCH, "limit": 5}
        original = await session.call_tool(
            "find_federal_awards",
            {
                "user_request": (
                    "For a briefing, list up to five contract awards with Puerto Rico as "
                    "place of performance from January 1 through February 1, 2025."
                ),
                "query": query,
            },
        )
        assert original.isError is False
        hold = original.structuredContent
        assert hold is not None
        assert hold["decision"] == "REVIEW_REQUIRED"
        assert hold["dispatch_state"] == "NOT_DISPATCHED"
        assert "REQUEST_INTENT_UNRESOLVED" in hold["governance"]["policy_reasons"]
        assert _records(backend) == []

        # A new request with the same structured filters, not a released hold.
        clarified = "List public federal contract awards in Puerto Rico"
        response = await session.call_tool(
            "find_federal_awards", {"user_request": clarified, "query": query}
        )

        assert response.isError is False
        envelope = response.structuredContent
        assert envelope is not None
        assert envelope["decision"] == "PERMIT"
        assert envelope["verification_state"] == "RESULT_VERIFIED"
        assert envelope["tool_executed"] is True
        calls = _records(backend)
        assert [call["method"] for call in calls] == ["search"]
        assert calls[0]["synthetic"] is True
        assert calls[0]["query"]["state_code"] == "PR"
        assert calls[0]["query"]["limit"] == 5

        provenance = envelope["provenance"]
        records = envelope["result"]["records"]
        assert provenance["records_returned"] == len(records) == 1
        rows = [
            (record["award_id"], record["award_amount"], provenance["source_type"])
            for record in records
        ]
        assert rows == [("FIXTURE-1", "123.45", "SYNTHETIC_TEST_FIXTURE")]

        print("First request: REVIEW_REQUIRED before dispatch; synthetic adapter entries: 0.")
        print(f"New request: {clarified} (same date range, place of performance and limit).")
        print("Synthetic Puerto Rico award briefing (not an agency spending total)")
        print("| Award ID | Reported award amount (USD) | Evidence source |")
        print("| --- | ---: | --- |")
        for award_id, amount, source_type in rows:
            print(f"| {award_id} | {amount} | {source_type} |")
        print(f"Decision: {envelope['decision']}; synthetic adapter entries: {len(calls)}.")
