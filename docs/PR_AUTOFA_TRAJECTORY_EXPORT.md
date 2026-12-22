# Offline synthetic trace export for AutoFA

This is a one-way export from the personal CivicGate pilot. It does not integrate a model judge, change policy, or give AutoFA execution authority. It does not connect to AutoFA Cloud, start a service, or include federal data.

## Run

With the existing CivicGate development dependencies:

    python tests/mcp/pr_award_autofa_trajectory.py
    python -m pytest -q tests/mcp/test_pr_award_autofa_trajectory.py tests/mcp/test_pr_award_human_review.py

The exporter prints one JSONL record per rollout. When saving this output, use UTF-8 JSONL without a byte-order mark. The top-level problem ID and run index distinguish rollouts; unscored traces do not claim a model or benchmark result. Evidence lives in individual steps because the generic AutoFA normalizer does not retain arbitrary top-level keys.

| Scenario | Expected terminal adapter evidence | Verified result |
| --- | --- | --- |
| Approve | 1, one matching synthetic adapter entry and gateway audit identity | GEO-PR, USD 120.00 reported award amount |
| Reject | 0, terminal local hold without invoking MCP | None |
| Cancel | 0, terminal local hold without invoking MCP | None |
| Approve; receipt intentionally unavailable | Unknown (JSON null), even though an MCP request was issued | None; do not report a payment or successful verified result |

The tool-call ID generated for JSONL is a local export identifier, not a gateway request ID. The audit and response share the gateway request ID; the adapter receipt is associated only within that single isolated MCP invocation and cross-checked against its typed query. This is not a general multi-call or distributed trace join. An absent file, incomplete audit or different identity never implies zero.

## Compatibility boundary

The schema was checked against NVIDIA's [generic JSONL row reader at d16baf19](https://github.com/NVIDIA/AutoFA/blob/d16baf19fcf0bb718f5292efa8093160bb89ba6a/src/autofa/data/gym_adapter.py). A local probe executes only the reviewed pure reader and normalization helpers (no-op diagnostics) and checks that the normalized response retains the step observations and tool-call arguments. This is not a full installed AutoFA/Parquet import or a detector run. No package, runtime or model was added to CivicGate.

The pinned reader probe accepted four emitted records and preserved the approved Puerto Rico filter, identifiers, receipt and verified result. The terminal adapter counts remained 1, 0, 0, and null, respectively. The focused exporter and approval suite passed 16 tests.

OpenShell remains a separate pending runtime check. This export has no dependency on a sandbox gateway and cannot be used as proof of OpenShell policy enforcement.
