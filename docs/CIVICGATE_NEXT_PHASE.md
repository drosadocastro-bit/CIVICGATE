# CivicGate after the hackathon: one analyst workflow

**Working scope:** personal repo only. One local MCP stdio channel, synthetic public-award data, READ only. Keep the competition snapshot intact unless the organizers confirm the rules in writing. No WRITE, live USAspending, model API spend, or external reviewer access is in scope.

**Mission:** An analyst writing a Puerto Rico briefing can tell what work happened where and what the award record actually supports. Lead with the analyst's question and one supported row. Put the architecture behind that story.

| Order | Work | Exit evidence | Pilot status |
| --- | --- | --- | --- |
| 1 | Clarify Puerto Rico work location vs. contractor address. | Ask before dispatch; execution location makes one synthetic read; contractor address is unsupported and makes zero. Missing work location stays unknown. | Covered by the offline geography pilot. |
| 2 | Add one analyst-triggered LangGraph review checkpoint for the fixed synthetic read. | No adapter call while waiting. Rejected, expired and cancelled requests do not dispatch. Exact approval hands the same immutable action to the ordinary gateway; replay cannot add another invocation within the pilot. | Covered by the in-process review pilot; distinct from a gateway hold. |
| 3 | Check that the briefing claim matches the supplied evidence. | Assert row ID, location type and award amount against the fixture; show that a payment claim is not established. Give an unscored reader the packet without the answer key. | Geography already has a packet cross-check; cold-read card is ready, no independent result. |
| 4 | Decide whether to promote the local work. | One reviewed diff, local tests on that diff, then a personal pull request with passing CI. | Only the synthetic pilot is in scope; the competition snapshot stays unchanged. |
| 5 | Evaluate whether more infrastructure earns its keep. | Add outlays only with a clear evidence contract (reported outlay vs. dated disbursement). Consider a model comparison only after freezing a small fixture set and agreeing on a spend ceiling. Consider a sandbox and optional K reviewer before a free-form agent. | Deferred. No change to production, tooling or permissions. |

## Authority and failure behavior

- Keep geography ambiguity and overly broad or semantically uncertain gateway requests separate from the demo-imposed approval of a bounded read. A human cannot turn a gateway DENY or unresolved gateway REVIEW_REQUIRED into PERMIT. A clarified request gets evaluated anew.
- LangGraph coordinates the review pilot; deterministic CivicGate policy remains the execution authority. Approval is specific to the displayed action, not the entire session. Stop on uncertain dispatch; do not retry automatically.
- Agent K can flag trace-integrity issues after a run. K does not grant permission, dispatch tools, or establish that a specific dollar or geography claim is supported. The fixture check and reviewer are separate. Prefer a documented local offline replay; do not install an unpinned skill or introduce a runtime dependency just for the demo.
- A synthetic test demonstrates the tested behavior only. It does not validate a live service, durable recovery or a federal analyst workflow in production. Any later external review requires separate authorization.

## What to measure

Capture per-run gateway decision, pre/post adapter counts keyed to the same request, the exact filter sent in the mock request, disposition of returned rows, and evidence fields used by the answer. Compare p50/p95 for the same warmed local path, with model latency, human wait, startup and live network explicitly excluded unless measured separately. Do not claim savings until there is a measured comparison with a manual workflow.
