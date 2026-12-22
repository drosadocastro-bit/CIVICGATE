"""Three fictitious contract awards; no live backend or user-supplied data."""

import json
from pathlib import Path

import httpx

# Award ID, recipient location, primary performance location, reported award amount.
PACKET = (
    ("GEO-PR", "FL", "PR", "120.00"),
    ("GEO-FL", "PR", "FL", "80.50"),
    ("GEO-UNKNOWN", "PR", None, "49.50"),
)


def geography_transport(ledger: Path, *, ignore_filter: bool = False) -> httpx.MockTransport:
    def respond(request: httpx.Request) -> httpx.Response:
        if request.method != "POST" or request.url.path != "/api/v2/search/spending_by_award/":
            return httpx.Response(404)
        payload = json.loads(request.content)
        with ledger.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"synthetic_http_request": payload}) + "\n")
        filters = payload["filters"]
        wanted = filters.get("place_of_performance_locations")
        if (
            wanted != [{"country": "USA", "state": "PR"}]
            or "recipient_locations" in filters
            or filters.get("time_period")
            != [{"start_date": "2025-01-01", "end_date": "2025-02-01"}]
        ):
            return httpx.Response(400)
        rows = [
            {
                "internal_id": i,
                "generated_internal_id": f"SYNTHETIC_{award_id}",
                "Award ID": award_id,
                "Recipient Name": f"FICTITIOUS RECIPIENT {i}",
                "Award Amount": amount,
                "Awarding Agency": "Fixture Agency",
            }
            for i, (award_id, _, performance, amount) in enumerate(PACKET, start=1)
            if ignore_filter or performance == wanted[0]["state"]
        ]
        limit = payload["limit"]
        return httpx.Response(
            200, json={"results": rows[:limit], "page_metadata": {"hasNext": len(rows) > limit}}
        )

    return httpx.MockTransport(respond)
