"""Dedicated geography pilot transport; never modifies the historical stdio fixture."""

import argparse
import json
import os
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pr_award_geography_fixture import geography_transport

from civicgate.adapters.usaspending import AdapterCall, USAspending
from civicgate.audit.trace import Trace
from civicgate.llm.mock import MockProvider
from civicgate.mcp.server import create_server
from civicgate.mcp.tools import Gateway
from civicgate.models.requests import Search


def _records(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


@asynccontextmanager
async def synthetic_stdio(
    directory: Path, mode: str = "geography"
) -> AsyncIterator[tuple[ClientSession, Path, Path]]:
    """Run the pilot against real SDK stdio, fixture-only, without inherited secrets."""
    root = Path(__file__).resolve().parents[2]
    audit = directory / "gateway-audit.jsonl"
    ledger = directory / "synthetic-dispatch.jsonl"
    env = {
        name: os.environ[name]
        for name in ("PATH", "SystemRoot", "TEMP", "TMP")
        if name in os.environ
    }
    env["PYTHONPATH"] = os.pathsep.join((str(root / "src"), str(root)))
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    parameters = StdioServerParameters(
        command=sys.executable,
        args=[
            "-B",
            __file__,
            "--audit-path",
            str(audit),
            "--backend-path",
            str(ledger),
            "--mode",
            mode,
        ],
        env=env,
    )
    with (directory / "server-stderr.txt").open("w", encoding="utf-8") as errors:
        async with (
            stdio_client(parameters, errlog=errors) as (read, write),
            ClientSession(read, write, read_timeout_seconds=timedelta(seconds=5)) as session,
        ):
            await session.initialize()
            yield session, audit, ledger


class GeographyDispatchAdapter(USAspending):
    def __init__(self, ledger: Path, *, ignore_filter: bool) -> None:
        super().__init__(
            transport=geography_transport(
                ledger.with_name("geography-mock-http.jsonl"), ignore_filter=ignore_filter
            ),
            fixture=True,
        )
        self.ledger = ledger

    async def search(self, query: Search) -> AdapterCall:
        with self.ledger.open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {"synthetic": True, "method": "search", "query": query.model_dump(mode="json")}
                )
                + "\n"
            )
        return await super().search(query)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-path", required=True, type=Path)
    parser.add_argument("--backend-path", required=True, type=Path)
    parser.add_argument("--mode", choices=("geography", "geography-unfiltered"), required=True)
    args = parser.parse_args()
    gateway = Gateway(
        GeographyDispatchAdapter(
            args.backend_path, ignore_filter=args.mode == "geography-unfiltered"
        ),
        MockProvider(),
        Trace(args.audit_path),
    )
    create_server(gateway).run(transport="stdio")


if __name__ == "__main__":
    main()
