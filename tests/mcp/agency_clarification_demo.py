"""Interactive, synthetic-only CivicGate agency clarification over MCP stdio.

Run from an editable development install: python tests/mcp/agency_clarification_demo.py
This demo composes the existing fixture, not the production server.
"""

import argparse
import asyncio
import json
import tempfile
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from langsmith import tracing_context
from test_a2_stdio import _records, synthetic_stdio

TOOL = "find_federal_awards"
ORIGINAL = "List public federal contract awards"
START_DATE = "2025-01-01"
END_DATE = "2025-02-01"
LIMIT = 5
# The offline demo has one known agency; this is not a federal agency registry.
FIXTURE_AGENCY = "Fixture Agency"


def select_agency(reply: object) -> str | None:
    if isinstance(reply, str) and reply.strip().casefold() == FIXTURE_AGENCY.casefold():
        return FIXTURE_AGENCY
    return None


def original_query() -> dict:
    return {"start_date": START_DATE, "end_date": END_DATE, "limit": LIMIT}


class State(TypedDict, total=False):
    phase: str
    agency: str


async def run_demo(simulate_mismatch: bool = False) -> int:
    with tempfile.TemporaryDirectory(prefix="civicgate-agency-demo-") as directory:
        async with synthetic_stdio(Path(directory)) as (session, audit, ledger):
            result_box = {}

            async def observe(label, request, query):
                count_before = len(_records(ledger))
                audit_before = len(_records(audit))
                result = await session.call_tool(TOOL, {"user_request": request, "query": query})
                obj = result.structuredContent
                if result.isError or not isinstance(obj, dict):
                    raise RuntimeError("MCP returned no governed response; do not retry.")
                events = _records(audit)[audit_before:]
                (policy,) = [event for event in events if event["stage"] == "policy"]
                count_after = len(_records(ledger))
                reasons = obj["governance"]["policy_reasons"]
                print(f"{label}: {obj['decision']} | {', '.join(reasons)}", flush=True)
                print(f"Gateway request ID: {policy['request_id']}", flush=True)
                print(
                    f"New synthetic adapter calls: {count_after - count_before}; "
                    f"total: {count_after}",
                    flush=True,
                )
                return obj, count_after - count_before

            async def initial(_state: State) -> State:
                obj, added = await observe("Original request", ORIGINAL, original_query())
                exact_hold = (
                    obj["decision"] == "REVIEW_REQUIRED"
                    and obj["governance"]["policy_reasons"] == ["QUERY_TOO_BROAD"]
                    and obj["dispatch_state"] == "NOT_DISPATCHED"
                    and added == 0
                )
                return {"phase": "clarify" if exact_hold else "stop"}

            def clarify(_state: State) -> State:
                agency = interrupt(
                    {
                        "question": "No search ran. Which awarding agency should I use?",
                        "agency": FIXTURE_AGENCY,
                        "preserved_filters": original_query(),
                    }
                )
                selected = select_agency(agency)
                if selected is None:
                    return {"phase": "cancelled"}
                return {"phase": "new_request", "agency": selected}

            async def resubmit(state: State) -> State:
                agency = state["agency"]
                # Use the same selected fixture agency for the request and structured filter.
                literal = json.dumps(agency, ensure_ascii=False)
                request = f"List public federal contract awards for agency named {literal}."
                proposed_agency = "Other Agency" if simulate_mismatch else agency
                query = original_query() | {"awarding_agency": proposed_agency}
                print(f"New request: {request}", flush=True)
                print(f"Proposed filters: {json.dumps(query, ensure_ascii=False)}", flush=True)
                obj, added = await observe("Gateway decision", request, query)
                if (
                    obj["decision"] == "PERMIT"
                    and obj["verification_state"] == "RESULT_VERIFIED"
                    and obj["provenance"]["source_type"] == "SYNTHETIC_TEST_FIXTURE"
                    and added == 1
                ):
                    records = obj["result"]["records"]
                    if any(row.get("awarding_agency") != agency for row in records):
                        print("Fixture returned an award outside the requested agency.", flush=True)
                        return {"phase": "blocked"}
                    result_box["records"] = records
                    return {"phase": "done"}
                return {"phase": "blocked"}

            graph = StateGraph(State)
            graph.add_node("initial", initial)
            graph.add_node("clarify", clarify)
            graph.add_node("resubmit", resubmit)
            graph.add_edge(START, "initial")
            graph.add_conditional_edges(
                "initial", lambda s: s["phase"], {"clarify": "clarify", "stop": END}
            )
            graph.add_conditional_edges(
                "clarify", lambda s: s["phase"], {"new_request": "resubmit", "cancelled": END}
            )
            graph.add_edge("resubmit", END)
            app = graph.compile(checkpointer=InMemorySaver())
            config = {"configurable": {"thread_id": "one-local-demo"}, "callbacks": []}
            print("CivicGate | Synthetic READ only | No live service", flush=True)
            with tracing_context(enabled=False):
                paused = await app.ainvoke({}, config)
                events = paused.get("__interrupt__", ())
                if not events:
                    print("No clarification route for this outcome.", flush=True)
                    return 2
                card = events[0].value
                print(f"{card['question']} (Available in this demo: {card['agency']})", flush=True)
                print(f"Keeping: {json.dumps(card['preserved_filters'])}", flush=True)
                while True:
                    try:
                        reply = input("Agency (blank to cancel): ")
                    except EOFError:
                        reply = ""
                    if not reply.strip() or select_agency(reply) is not None:
                        break
                    # Keep the same pause; rejected input never reaches the gateway.
                    print(
                        f"Type {card['agency']} to select the demo agency, or leave blank to cancel.",
                        flush=True,
                    )
                    print(
                        f"No search ran. Synthetic adapter calls so far: {len(_records(ledger))}.",
                        flush=True,
                    )
                final = await app.ainvoke(Command(resume=reply), config)

            if final["phase"] == "cancelled":
                print("Cancelled. No follow-up search ran.", flush=True)
                return 0
            if final["phase"] == "blocked":
                print("No verified result. No retry.", flush=True)
                return 2
            for row in result_box["records"]:
                print(
                    f"{row['award_id']} | {row['awarding_agency']} | "
                    f"Award USD {row['award_amount']} | SYNTHETIC_TEST_FIXTURE",
                    flush=True,
                )
            return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--simulate-agency-mismatch",
        action="store_true",
        help="Show the synthetic negative-control outcome.",
    )
    args = parser.parse_args()
    try:
        raise SystemExit(asyncio.run(run_demo(args.simulate_agency_mismatch)))
    except KeyboardInterrupt:
        raise SystemExit(130) from None
