"""Focused evidence for the synthetic review hold and the actual MCP entry."""

import asyncio
from decimal import Decimal

import pr_award_geography_demo as geography
import pytest
from pr_award_human_review import Review


@pytest.mark.asyncio
async def test_approval_over_actual_synthetic_stdio_and_replay() -> None:
    review = Review()
    card = await review.begin()
    assert card["state"] == "DEMO_HUMAN_HOLD"
    assert card["action"]["query"]["state_code"] == "PR"
    assert review.search_attempts == 0
    assert review.result is None
    approval = f"APPROVE {card['review_id']}"
    assert await review.finish(approval) == "VERIFIED_SYNTHETIC_READ"
    assert review.result == (["GEO-PR"], Decimal("120.00"), 1)
    assert await review.finish(approval) == "NO_PENDING_REVIEW"
    assert review.search_attempts == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("operation", "expected"),
    [
        ("reject", "REJECTED"),
        ("expire", "EXPIRED"),
        ("wrong_id", "BLOCKED"),
        ("blank", "CANCELLED"),
        ("changed_action", "BLOCKED"),
    ],
)
async def test_closed_outcomes_do_not_dispatch(
    operation: str, expected: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    ticks = [1.0]
    review = Review(now=lambda: ticks[0])
    card = await review.begin()
    approval = f"APPROVE {card['review_id']}"
    reply = approval
    if operation == "reject":
        reply = f"REJECT {card['review_id']}"
    elif operation == "expire":
        ticks[0] = 61.0
    elif operation == "wrong_id":
        reply = "APPROVE wrong-id"
    elif operation == "blank":
        reply = ""
    elif operation == "changed_action":
        monkeypatch.setitem(geography.PERFORMANCE_FILTER, "state_code", "FL")
    assert await review.finish(reply) == expected
    assert await review.finish(approval) == "NO_PENDING_REVIEW"
    assert review.search_attempts == 0
    assert review.result is None


@pytest.mark.asyncio
async def test_duplicate_concurrent_resume_never_retries_after_error() -> None:
    async def failed_search() -> tuple[list[str], Decimal, int]:
        await asyncio.sleep(0)
        raise ValueError("Synthetic adapter count unknown")

    review = Review(search=failed_search)
    card = await review.begin()
    approval = f"APPROVE {card['review_id']}"
    outputs = await asyncio.gather(review.finish(approval), review.finish(approval))
    assert sorted(outputs) == ["NO_PENDING_REVIEW", "UNVERIFIED"]
    assert review.search_attempts == 1
    assert review.result is None


@pytest.mark.asyncio
async def test_dispatched_action_stays_bound_after_stdio_start(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from contextlib import asynccontextmanager

    import pr_award_geography_stdio

    original = pr_award_geography_stdio.synthetic_stdio

    @asynccontextmanager
    async def start_then_drift(*args, **kwargs):
        async with original(*args, **kwargs) as session:
            monkeypatch.setitem(geography.PERFORMANCE_FILTER, "state_code", "FL")
            monkeypatch.setattr(geography, "TOOL", "not_the_approved_tool")
            monkeypatch.setattr(geography, "MCP_REQUEST", "not the approved request")
            yield session

    monkeypatch.setattr(pr_award_geography_stdio, "synthetic_stdio", start_then_drift)
    review = Review()
    card = await review.begin()
    assert card["action"]["query"]["state_code"] == "PR"
    assert await review.finish(f"APPROVE {card['review_id']}") == "VERIFIED_SYNTHETIC_READ"
    assert review.result == (["GEO-PR"], Decimal("120.00"), 1)
