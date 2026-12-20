"""Exercise the actual interactive demo entry point with scripted analyst replies."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

DEMO = Path(__file__).with_name("agency_clarification_demo.py")
DATES_LIMIT = {"start_date": "2025-01-01", "end_date": "2025-02-01", "limit": 5}


@pytest.mark.parametrize(
    "replies,args,expected_code,expected_proposal,expected_reason,total,rejected",
    [
        ("Fixture Agency\n", [], 0, "Fixture Agency", "BOUNDED_PUBLIC_RESEARCH", 1, 0),
        (
            "Which awarding agency should I use?\nFixture Agency\n",
            [],
            0,
            "Fixture Agency",
            "BOUNDED_PUBLIC_RESEARCH",
            1,
            1,
        ),
        ("Which awarding agency should I use?\nOther Agency\n\n", [], 0, None, None, 0, 2),
        ("Other Agency\n", [], 0, None, None, 0, 1),
        ("  fixture agency  \n", [], 0, "Fixture Agency", "BOUNDED_PUBLIC_RESEARCH", 1, 0),
        (
            "Fixture Agency\n",
            ["--simulate-agency-mismatch"],
            2,
            "Other Agency",
            "NAME_LITERAL_PROPOSAL_MISMATCH",
            0,
            0,
        ),
        ("\n", [], 0, None, None, 0, 0),
    ],
)
def test_clarification_terminal(
    replies, args, expected_code, expected_proposal, expected_reason, total, rejected
):
    root = DEMO.parents[2]
    env = {**os.environ, "PYTHONPATH": str(root / "src"), "PYTHONUTF8": "1"}
    result = subprocess.run(
        [sys.executable, "-B", str(DEMO), *args],
        input=replies,
        cwd=root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    output = result.stdout
    assert result.returncode == expected_code, (output, result.stderr)
    assert output.count("Original request: REVIEW_REQUIRED | QUERY_TOO_BROAD") == 1
    assert "New synthetic adapter calls: 0; total: 0" in output
    before, _, after = output.partition("Agency (blank to cancel): ")
    assert before.count("Gateway request ID: ") == 1
    assert "Gateway decision:" not in before
    prompt = "Agency (blank to cancel): "
    assert output.count(prompt) == 1 + rejected
    assert output.count("No search ran. Synthetic adapter calls so far: 0.") == rejected
    assert "Which awarding agency should I use?" not in after
    if rejected:
        corrections = after.rsplit(prompt, 1)[0]
        assert "New request:" not in corrections
        assert "Gateway request ID:" not in corrections
        assert "Gateway decision:" not in corrections
    if expected_proposal is None:
        assert "Cancelled. No follow-up search ran." in after
        assert "Gateway request ID:" not in after
        assert "Gateway decision:" not in after
        assert "FIXTURE-1" not in after
        return
    assert after.count("Gateway request ID: ") == 1
    ids = [
        line.partition(": ")[2]
        for line in output.splitlines()
        if line.startswith("Gateway request ID: ")
    ]
    assert len(set(ids)) == 2
    assert (
        f"New request: List public federal contract awards for agency named {json.dumps('Fixture Agency')}."
        in after
    )
    filters = next(
        line.partition(": ")[2]
        for line in after.splitlines()
        if line.startswith("Proposed filters: ")
    )
    assert json.loads(filters) == DATES_LIMIT | {"awarding_agency": expected_proposal}
    assert expected_reason in after
    assert f"New synthetic adapter calls: {total}; total: {total}" in after
    if expected_code == 0:
        assert "FIXTURE-1 | Fixture Agency | Award USD 123.45 | SYNTHETIC_TEST_FIXTURE" in after
    else:
        assert "FIXTURE-1" not in after
