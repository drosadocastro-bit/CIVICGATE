"""One-process LangGraph human hold for the fixed, synthetic geography READ."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Awaitable, Callable
from decimal import Decimal
from time import monotonic
from typing import TypedDict
from uuid import uuid4

import pr_award_geography_demo as geography
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from langsmith import tracing_context

Search = Callable[[], Awaitable[tuple[list[str], Decimal, int]]]


def action_snapshot() -> str:
    return json.dumps(
        {
            "source": "SYNTHETIC_TEST_FIXTURE",
            "tool": geography.TOOL,
            "user_request": geography.MCP_REQUEST,
            "query": geography.PERFORMANCE_FILTER,
        },
        sort_keys=True,
        separators=(",", ":"),
    )


class State(TypedDict, total=False):
    phase: str


class Review:
    """Single-use local checkpoint, not a durable authorization system."""

    def __init__(
        self,
        *,
        search: Search = geography.search_performance,
        now: Callable[[], float] = monotonic,
        lifetime: float = 60,
    ) -> None:
        self.review_id = uuid4().hex
        self.result: tuple[list[str], Decimal, int] | None = None
        self.search_attempts = 0
        self._action = action_snapshot()
        self._now = now
        self._deadline = now() + lifetime
        self._status = "NEW"
        self._lock = asyncio.Lock()
        self._config = {"configurable": {"thread_id": self.review_id}, "callbacks": []}

        def human(_state: State) -> State:
            answer = interrupt(
                {
                    "state": "DEMO_HUMAN_HOLD",
                    "review_id": self.review_id,
                    "action": json.loads(self._action),
                }
            )
            if self._now() >= self._deadline:
                return {"phase": "EXPIRED"}
            if answer == "":
                return {"phase": "CANCELLED"}
            if answer == f"REJECT {self.review_id}":
                return {"phase": "REJECTED"}
            if answer != f"APPROVE {self.review_id}" or action_snapshot() != self._action:
                return {"phase": "BLOCKED"}
            return {"phase": "APPROVED"}

        async def dispatch(_state: State) -> State:
            if self.search_attempts or action_snapshot() != self._action:
                return {"phase": "BLOCKED"}
            if self._now() >= self._deadline:
                return {"phase": "EXPIRED"}
            self.search_attempts += 1
            try:
                self.result = await search()
            except Exception:
                # An adapter call may have happened. Do not claim zero or retry.
                return {"phase": "UNVERIFIED"}
            return {"phase": "VERIFIED_SYNTHETIC_READ"}

        graph = StateGraph(State)
        graph.add_node("human", human)
        graph.add_node("dispatch", dispatch)
        graph.add_edge(START, "human")
        graph.add_conditional_edges(
            "human", lambda s: s["phase"] == "APPROVED", {True: "dispatch", False: END}
        )
        graph.add_edge("dispatch", END)
        self._app = graph.compile(checkpointer=InMemorySaver())

    async def begin(self) -> dict:
        async with self._lock:
            if self._status != "NEW":
                raise RuntimeError("Review already started")
            self._status = "CLOSED"  # Stay closed if graph startup fails.
            with tracing_context(enabled=False):
                paused = await self._app.ainvoke({"phase": "NEW"}, self._config)
            (event,) = paused["__interrupt__"]
            self._status = "WAITING"
            return event.value

    async def finish(self, answer: str) -> str:
        async with self._lock:
            if self._status != "WAITING":
                return "NO_PENDING_REVIEW"
            self._status = "CLOSED"  # Consume before resume, including cancellation or errors.
            with tracing_context(enabled=False):
                final = await self._app.ainvoke(Command(resume=answer), self._config)
            return final["phase"]


async def run() -> int:
    review = Review()
    card = await review.begin()
    print("CivicGate | synthetic READ only | 60-second local review", flush=True)
    print("Demo hold, not gateway REVIEW_REQUIRED; normal gateway policy still applies.")
    print(json.dumps(card, indent=2), flush=True)
    print("Synthetic adapter calls while waiting: 0", flush=True)
    try:
        answer = input("Type APPROVE or REJECT followed by the review ID: ")
    except EOFError:
        answer = ""
    outcome = await review.finish(answer.strip())
    print(outcome)
    if review.result is not None:
        ids, amount, calls = review.result
        print(f"Adapter calls: {calls} simulated")
        print(f"{', '.join(ids)} | USD {amount:.2f} awarded; not evidence of payment")
    elif review.search_attempts:
        print("Adapter count not verified. No retry.")
    else:
        print("Adapter calls: 0")
    return 2 if outcome == "UNVERIFIED" else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(run()))
