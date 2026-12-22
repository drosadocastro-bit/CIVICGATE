import json

import pytest
from pr_award_autofa_trajectory import capture, matching_count
from pr_award_human_review import action_snapshot


@pytest.mark.asyncio
async def test_three_rollouts_have_distinct_correlated_outcomes() -> None:
    approve, reject, cancel = [await capture(choice) for choice in ("approve", "reject", "cancel")]
    assert len({row["review_id"] for row in (approve, reject, cancel)}) == 3
    assert approve["outcome"] == "VERIFIED_SYNTHETIC_READ"
    assert approve["verified_result"] == {
        "award_ids": ["GEO-PR"],
        "reported_award_amount_usd": "120.00",
    }
    assert approve["evidence"]["adapter_calls"] == 1
    assert approve["evidence"]["adapter_receipt"]["query"]["state_code"] == "PR"
    for row, expected in ((reject, "REJECTED"), (cancel, "CANCELLED")):
        assert row["outcome"] == expected
        assert row["verified_result"] is None
        assert row["evidence"] == {"ledger_state": "COMPLETE_LOCAL_NO_DISPATCH", "adapter_calls": 0}


@pytest.mark.parametrize("case", ["missing", "empty", "partial", "wrong_id", "wrong_query"])
def test_partial_or_mismatched_evidence_is_unknown(case) -> None:
    from civicgate.models.requests import Search

    action = json.loads(action_snapshot())
    receipt = {
        "synthetic": True,
        "method": "search",
        "query": Search.model_validate(action["query"]).model_dump(mode="json"),
    }
    audit = [
        {"request_id": "observed", "stage": "policy"},
        {"request_id": "observed", "stage": "execution_started"},
    ]
    request_id = "observed"
    receipts = [receipt]
    if case == "missing":
        receipts = None
    elif case == "empty":
        receipts = []
    elif case == "partial":
        audit.pop()
    elif case == "wrong_id":
        request_id = "unrelated"
    else:
        receipt["query"]["state_code"] = "FL"
    assert matching_count(action, request_id, audit, receipts) is None


@pytest.mark.asyncio
async def test_parsed_jsonl_retains_evidence_and_no_synthetic_model_outcome() -> None:
    from pr_award_autofa_trajectory import parsed_row

    rows = [
        parsed_row(await capture(choice), idx)
        for idx, choice in enumerate(("approve", "reject", "cancel"))
    ]
    jsonl = "\n".join(json.dumps(row, allow_nan=False) for row in rows)
    parsed = [json.loads(line) for line in jsonl.splitlines()]
    assert [row["run_idx"] for row in parsed] == [0, 1, 2]
    for row in parsed:
        assert set(row) == {"problem_id", "question", "run_idx", "steps"}
    approved_steps = parsed[0]["steps"]
    assert approved_steps[1]["tool_calls"][0]["arguments"]["query"]["state_code"] == "PR"
    assert approved_steps[-1]["observation"]["evidence"]["adapter_calls"] == 1
    for row in parsed[1:]:
        assert "tool_calls" not in row["steps"][1]
        assert row["steps"][-1]["observation"]["evidence"]["adapter_calls"] == 0


@pytest.mark.asyncio
async def test_intentionally_unobserved_receipt_survives_jsonl_as_null() -> None:
    from pr_award_autofa_trajectory import parsed_row

    captured = await capture("approve", hide_adapter_receipt=True)
    row = json.loads(json.dumps(parsed_row(captured, 3), allow_nan=False))
    assert row["run_idx"] == 3
    observation = row["steps"][-1]["observation"]
    assert observation["outcome"] == "UNVERIFIED"
    assert observation["verified_result"] is None
    evidence = observation["evidence"]
    assert evidence["mcp_invoked"] is True
    assert evidence["gateway_decision"] == "PERMIT"
    assert evidence["request_id"]
    assert evidence["adapter_calls"] is None
    assert evidence["negative_control"] == "INTENTIONALLY_UNOBSERVED_ADAPTER_RECEIPT"
    assert "adapter_receipt" not in evidence
