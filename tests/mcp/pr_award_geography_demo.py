"""Interactive synthetic-only location clarification for the fixed PR briefing."""

import asyncio
import unicodedata
from collections.abc import Awaitable, Callable
from decimal import Decimal

from pr_award_geography_fixture import PACKET

AMBIGUOUS_REQUEST = "¿Qué contratos hay en Puerto Rico?"
CLARIFICATION = "¿Dónde se hace el trabajo o dónde está registrado el contratista?"
UNSUPPORTED = (
    "Este demo no permite buscar por dirección del contratista. "
    "No usé otro filtro y no hice ninguna llamada al backend."
)
# Fixed canonical request for this exact fixture after explicit analyst confirmation.
MCP_REQUEST = "List public federal contract awards in Puerto Rico"
TOOL = "find_federal_awards"
PERFORMANCE_FILTER = {
    "start_date": "2025-01-01",
    "end_date": "2025-02-01",
    "state_code": "PR",
    "limit": 5,
}


def briefing(envelope: dict) -> tuple[list[str], Decimal]:
    """Cross-check the result against the supplied packet, not a live data claim."""
    if (
        envelope.get("decision") != "PERMIT"
        or envelope.get("verification_state") != "RESULT_VERIFIED"
        or not envelope.get("tool_executed")
        or envelope["provenance"]["source_type"] != "SYNTHETIC_TEST_FIXTURE"
        or envelope["provenance"]["truncated"]
    ):
        raise ValueError("No complete verified synthetic result")
    records = envelope["result"]["records"]
    expected = {key: Decimal(amount) for key, _, perf, amount in PACKET if perf == "PR"}
    actual = {row["award_id"]: Decimal(row["award_amount"]) for row in records}
    if len(actual) != len(records) or len(records) != envelope["provenance"]["records_returned"]:
        raise ValueError("Duplicate or inconsistent result")
    if actual != expected:
        raise ValueError("Award ID or amount not supported by the supplied performance packet")
    return list(actual), sum(actual.values(), Decimal("0.00"))


async def search_performance() -> tuple[list[str], Decimal, int]:
    """Start the mock MCP server only after the analyst confirms performance."""
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from pr_award_geography_stdio import _records, synthetic_stdio

    # Capture the exact action before startup can suspend this coroutine.
    tool, request, query = TOOL, MCP_REQUEST, PERFORMANCE_FILTER.copy()

    with TemporaryDirectory(prefix="civicgate-geography-") as directory:
        async with synthetic_stdio(Path(directory), "geography") as (session, _, ledger):
            response = await session.call_tool(tool, {"user_request": request, "query": query})
            if response.isError or not isinstance(response.structuredContent, dict):
                raise ValueError("No governed MCP response")
            calls = _records(ledger)
            count = len(calls)
            if count != 1 or calls[0]["method"] != "search":
                raise ValueError("Unexpected synthetic adapter count")
            ids, amount = briefing(response.structuredContent)
            return ids, amount, count


async def clarify_and_search(
    read: Callable[[str], str],
    emit: Callable[[str], None],
    search: Callable[[], Awaitable[tuple[list[str], Decimal, int]]] = search_performance,
) -> int:
    emit("CivicGate | READ sintético | Sin servicios en vivo")
    emit(AMBIGUOUS_REQUEST)
    emit(CLARIFICATION)
    emit("1. Lugar de ejecución")
    emit("2. Dirección del contratista")

    for _ in range(3):
        try:
            answer = read("Elige 1 o 2 (Enter para cancelar): ")
        except EOFError:
            answer = ""
        answer = "".join(
            c
            for c in unicodedata.normalize("NFKD", answer).casefold()
            if not unicodedata.combining(c)
        )
        normalized = " ".join(answer.split())
        if not normalized:
            emit("Cancelado. No hice ninguna llamada al backend.")
            return 0
        if normalized in {"2", "direccion del contratista"}:
            emit(UNSUPPORTED)
            return 0
        if normalized in {"1", "lugar de ejecucion"}:
            try:
                ids, amount, calls = await search()
            except ValueError:
                emit("No hay un resultado verificable. No se reintentó la búsqueda.")
                return 2
            emit(f"PERMIT | {calls} llamada simulada al adaptador")
            emit(f"{', '.join(ids)} | USD {amount:.2f} adjudicados; el registro no prueba un pago")
            return 0
        emit("Selecciona una de las dos opciones; todavía no se ha buscado.")

    emit("Sin aclaración válida. No hice ninguna llamada al backend.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(
            asyncio.run(clarify_and_search(input, lambda line: print(line, flush=True)))
        )
    except KeyboardInterrupt:
        raise SystemExit(130) from None
