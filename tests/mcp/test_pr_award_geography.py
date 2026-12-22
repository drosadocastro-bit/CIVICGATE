"""Offline MCP briefing: recipient address is not place of performance."""

from decimal import Decimal
from pathlib import Path

import pytest
from pr_award_geography_demo import (
    AMBIGUOUS_REQUEST,
    CLARIFICATION,
    TOOL,
    UNSUPPORTED,
    briefing,
    clarify_and_search,
)
from pr_award_geography_demo import MCP_REQUEST as REQUEST
from pr_award_geography_stdio import _records, synthetic_stdio
from test_a2_stdio import SEARCH


async def test_performance_briefing_end_to_end(tmp_path: Path) -> None:
    query = SEARCH | {"limit": 5}
    async with synthetic_stdio(tmp_path, "geography") as (session, audit, ledger):
        hold = await session.call_tool(
            TOOL,
            {
                "user_request": "List public federal contract awards",
                "query": {key: val for key, val in query.items() if key != "state_code"},
            },
        )
        assert not hold.isError
        assert hold.structuredContent["decision"] == "REVIEW_REQUIRED"
        assert hold.structuredContent["governance"]["policy_reasons"] == ["QUERY_TOO_BROAD"]
        assert hold.structuredContent["dispatch_state"] == "NOT_DISPATCHED"
        assert _records(ledger) == []
        assert _records(ledger.with_name("geography-mock-http.jsonl")) == []
        print("Unscoped request: REVIEW_REQUIRED; 0 synthetic calls.")
        print("Analyst selects primary place of performance: Puerto Rico.")
        reply = await session.call_tool(TOOL, {"user_request": REQUEST, "query": query})
        assert not reply.isError
        envelope = reply.structuredContent
        assert hold.structuredContent["request_id"] != envelope["request_id"]
        assert briefing(envelope) == (["GEO-PR"], Decimal("120.00"))
        assert envelope["governance"]["policy_reasons"] == ["BOUNDED_PUBLIC_RESEARCH"]
        (entry,) = _records(ledger)
        (call,) = _records(ledger.with_name("geography-mock-http.jsonl"))
        assert entry["synthetic"] is True and entry["method"] == "search"
        assert entry["query"]["state_code"] == "PR"
        filters = call["synthetic_http_request"]["filters"]
        assert filters["place_of_performance_locations"] == [{"state": "PR", "country": "USA"}]
        assert "recipient_locations" not in filters
        assert sum(event["stage"] == "execution_started" for event in _records(audit)) == 1
        print("Scoped request: PERMIT; 1 synthetic adapter entry.")
        print("GEO-PR (recipient FL): included; USD 120.00 reported award amount.")
        print("Supplied packet only: GEO-FL excluded; GEO-UNKNOWN not classified as outside PR.")
        print("No payment claim, no population total, no live service.")


async def test_schema_valid_unfiltered_fixture_cannot_support_claim(tmp_path: Path) -> None:
    async with synthetic_stdio(tmp_path, "geography-unfiltered") as (session, _, ledger):
        reply = await session.call_tool(
            TOOL, {"user_request": REQUEST, "query": SEARCH | {"limit": 5}}
        )
        assert not reply.isError
        envelope = reply.structuredContent
        assert envelope["decision"] == "PERMIT"
        assert envelope["verification_state"] == "RESULT_VERIFIED"
        assert len(_records(ledger)) == 1
        assert len(_records(ledger.with_name("geography-mock-http.jsonl"))) == 1
        with pytest.raises(ValueError, match="not supported"):
            briefing(envelope)


@pytest.mark.parametrize(
    "answers,expected",
    [
        (["2"], UNSUPPORTED),
        (["Dirección del contratista"], UNSUPPORTED),
        (["?", "Dirección del contratista"], UNSUPPORTED),
        ([""], "Cancelado."),
        (["both", "PR", "?", "unused"], "Sin aclaración válida."),
    ],
)
async def test_address_cancel_or_invalid_never_calls_mcp(answers: list[str], expected: str) -> None:
    outputs = []
    replies = iter(answers)

    async def forbidden() -> tuple[list[str], Decimal, int]:
        pytest.fail("Location was not confirmed; no MCP session may start")

    status = await clarify_and_search(lambda _: next(replies), outputs.append, forbidden)
    assert status == 0
    assert outputs[1:3] == [AMBIGUOUS_REQUEST, CLARIFICATION]
    assert any(expected in line for line in outputs)
    assert not any("PERMIT" in line for line in outputs)


async def test_interactive_performance_confirmation_runs_real_mcp_stdio() -> None:
    outputs = []
    replies = iter(["las dos", " Lugar de ejecución "])

    def read(_: str) -> str:
        assert CLARIFICATION in outputs
        assert not any("PERMIT" in line for line in outputs)
        return next(replies)

    assert await clarify_and_search(read, outputs.append) == 0
    assert "Selecciona una de las dos opciones; todavía no se ha buscado." in outputs
    assert outputs[-2:] == [
        "PERMIT | 1 llamada simulada al adaptador",
        "GEO-PR | USD 120.00 adjudicados; el registro no prueba un pago",
    ]
