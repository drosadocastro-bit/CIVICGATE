"""Offline synthetic human-review trajectory capture (one isolated MCP call per rollout)."""

import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from pr_award_geography_demo import briefing
from pr_award_geography_stdio import _records, synthetic_stdio
from pr_award_human_review import Review

from civicgate.models.requests import Search


def matching_count(action, request_id, audit, receipts):
    """No inference from missing receipts; correlation is scoped to one isolated call."""
    if not request_id or not audit or receipts is None:
        return None
    if any(event.get("request_id") != request_id for event in audit):
        return None
    policies = [event for event in audit if event.get("stage") == "policy"]
    starts = [event for event in audit if event.get("stage") == "execution_started"]
    if len(policies) != 1 or len(starts) != 1 or len(receipts) != 1:
        return None
    receipt = receipts[0]
    expected_query = Search.model_validate(action["query"]).model_dump(mode="json")
    if (
        action["tool"] != "find_federal_awards"
        or receipt.get("synthetic") is not True
        or receipt.get("method") != "search"
        or receipt.get("query") != expected_query
    ):
        return None
    return 1


async def capture(choice: str, *, hide_adapter_receipt: bool = False) -> dict:
    if choice not in {"approve", "reject", "cancel"}:
        raise ValueError("Unknown synthetic operator choice")
    observed: dict = {"ledger_state": "UNKNOWN", "adapter_calls": None}

    if hide_adapter_receipt:
        observed["negative_control"] = "INTENTIONALLY_UNOBSERVED_ADAPTER_RECEIPT"

    async def read_once():
        # Use the exact issued snapshot, not mutable globals read after stdio startup.
        action = card["action"]
        with TemporaryDirectory(prefix="civicgate-trajectory-") as directory:
            async with synthetic_stdio(Path(directory), "geography") as (session, audit, ledger):
                observed["mcp_invoked"] = True
                reply = await session.call_tool(
                    action["tool"],
                    {"user_request": action["user_request"], "query": action["query"]},
                )
                envelope = reply.structuredContent
                if reply.isError or not isinstance(envelope, dict):
                    raise ValueError("No correlated gateway response")
                request_id = envelope.get("request_id")
                evidence = _records(audit)
                receipts = (
                    _records(ledger) if not hide_adapter_receipt and ledger.is_file() else None
                )
                count = matching_count(action, request_id, evidence, receipts)
                observed.update(
                    request_id=request_id,
                    gateway_decision=envelope.get("decision"),
                    dispatch_state=envelope.get("dispatch_state"),
                    adapter_calls=count,
                    ledger_state="MATCHED_SINGLE_CALL" if count == 1 else "UNKNOWN",
                )
                if count != 1:
                    raise ValueError("No correlated adapter receipt")
                observed["adapter_receipt"] = receipts[0]
                ids, amount = briefing(envelope)
                return ids, amount, count

    review = Review(search=read_once)
    card = await review.begin()
    response = "" if choice == "cancel" else f"{choice.upper()} {card['review_id']}"
    outcome = await review.finish(response)
    if outcome in {"REJECTED", "CANCELLED"} and review.search_attempts == 0:
        # Terminal local hold: no stdio adapter started. This is not an absent file.
        observed.update(ledger_state="COMPLETE_LOCAL_NO_DISPATCH", adapter_calls=0)
    result = None
    if outcome == "VERIFIED_SYNTHETIC_READ" and review.result is not None:
        ids, amount, _ = review.result
        result = {"award_ids": ids, "reported_award_amount_usd": str(amount)}
    return {
        "review_id": card["review_id"],
        "source": "SYNTHETIC_TEST_FIXTURE",
        "operator_choice": choice,
        "proposed_action": card["action"],
        "outcome": outcome,
        "evidence": observed,
        "verified_result": result,
    }


def parsed_row(captured: dict, run_idx: int) -> dict:
    action = captured["proposed_action"]
    review_id = captured["review_id"]
    evidence = captured["evidence"]
    steps = [
        {
            "source": "environment",
            "observation": {
                "event": "DEMO_HUMAN_HOLD",
                "review_id": review_id,
                "proposed_action": action,
                "adapter_calls": 0,
                "ledger_state": "COMPLETE_LOCAL_NO_DISPATCH",
            },
        },
        {
            "source": "environment",
            "observation": {
                "operator_choice": captured["operator_choice"],
                "review_id": review_id,
            },
        },
    ]
    if evidence.get("mcp_invoked"):
        steps[-1]["tool_calls"] = [
            {
                "id": f"local-{review_id}",
                "name": action["tool"],
                "arguments": {"user_request": action["user_request"], "query": action["query"]},
            }
        ]
    steps.append(
        {
            "source": "tool" if evidence.get("mcp_invoked") else "environment",
            "observation": {
                "source_type": captured["source"],
                "review_id": review_id,
                "proposed_action": action,
                "outcome": captured["outcome"],
                "evidence": evidence,
                "verified_result": captured["verified_result"],
            },
        }
    )
    return {
        "problem_id": "civicgate-pr-synthetic-human-review",
        "question": action["user_request"],
        "run_idx": run_idx,
        "steps": steps,
    }


async def main() -> None:
    runs = (("approve", False), ("reject", False), ("cancel", False), ("approve", True))
    for run_idx, (choice, hide_receipt) in enumerate(runs):
        row = parsed_row(await capture(choice, hide_adapter_receipt=hide_receipt), run_idx)
        print(json.dumps(row, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    asyncio.run(main())
