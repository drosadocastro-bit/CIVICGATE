# Post-Submission Documentation — November 29, 2026

**Supplemental personal-repository documentation.** This note is maintained for the ongoing [personal research repository](https://github.com/drosadocastro-bit/CIVICGATE), separately from the [competition repository](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research). It clarifies existing evidence; it does not update the competition repository, rerun an experiment, replace a submission or authorize execution. The technical analysis below concerns the pinned submitted sources, not a claim that every demonstration component is present in the personal checkout.

This adaptation starts from personal `main` at `242cbf4e4f6351a728d78a6cb3b229a6e5fba001`, tree `e8ce25fc6fd03194975e6b38c9880769a109ed17`. Only this note and its README references are changed. The separately retained FINAL-DOC-001 audit package and all historical evidence remain unchanged.

## Snapshot and evidence scope

Original repository-link submission material and the final five-slide deck identify **`98e8abf0449ae3e9f2d8e3ba2b35796327e7c721`**, tree **`ce3b0f7669300cec5929bdd4ddf4c4ab88d4eb8f`**. The organizer's November 24 receipt confirms receipt through Qualtrics, but does not identify uploaded attachment hashes. The local originals establish the declared source snapshot; they are not a server-side attestation of uploaded bytes. Those originals include both a mutable repository URL and an immutable source reference. Which revision the judges will select is not established; assuming they will use `main` is not verification. This personal note is not represented as part of the submitted candidate or as material the organizers have agreed to evaluate.

The earlier evaluation report pins **`795a3242a351b0cf31e7b70044569106d3f7647f`** for its historical CI and tests. Both references are retained: the report's evaluation baseline and the later declared submitted source are different evidence scopes. References below pin the submitted snapshot unless otherwise stated. No historical PASS is a newly reproduced result in this note. [C1, C2, E3, E6]

As inspected on November 29, official `main` is **`8b65c6c35111c3c415a9e7104c6c3b84d82febd3`**. Relative to the submission, seven files changed: README, three MCP metadata reports, one optional metadata implementation and two test files. These November 24–25 changes include code; they are not merely documentation and are not retroactively part of the submitted snapshot. [D1]

## Three outcomes, with separate execution evidence

| Outcome | Implemented meaning | Evidence and limit |
| --- | --- | --- |
| PERMIT | Policy allows a particular bounded invocation; the issued binding must be consumed against that invocation before dispatch. | Permission is not successful retrieval or independent factual verification. Result validation can still fail. [S2, S5] |
| DENY | Ordered policy checks reject prohibited authority, invalid scope/input, or active containment. | A favorable Judge cannot annul DENY. Pre-dispatch denial does not invoke the backend; deterministic denial may skip the Judge. [S1, S2, S9] |
| REVIEW_REQUIRED | Unresolved intent, consequential interpretation, insufficient semantic evidence, unavailable prerequisites, or result ambiguity require clarification/review. | Pre-dispatch review withholds binding and dispatch. An authorized lookup can also be followed by review of ambiguous recipients or unconfirmed identity; do not infer zero earlier dispatch from the final label alone. [S1, S2] |
| Technical failure | A model, transport, schema, provenance, or backend operation failed. | Preserve status, error, validation state and execution observations alongside policy. An authorized attempted read can retain PERMIT while returning ERROR and no usable result. Failure is not a successful abstention-quality score or an executed procurement decision. [S2, S6, S7, S13] |

The Gateway records the proposal, policy decision and completed envelope under a request identity, with execution and binding observations where applicable. A malformed MCP protocol request can be rejected by the SDK before Gateway evaluation; no policy decision should be invented for it. Trace redaction and hashes support bounded auditability, not cryptographic human identity, complete secrecy against arbitrary inputs, or production durability. [S2, S11, E9]

**Abstention can be a valid governance outcome.** It can preserve an authority boundary even when the planner did not answer correctly. The human remains responsible for consequential decisions. The implemented policy disposition is `REVIEW_REQUIRED`. Describing that as a need for human review does not establish a reviewer login, approval-code service, review queue or execution-resumption workflow. No such integrated capability is established by the reviewed source or historical demonstrations. [S1, S2, E1, E3]

## Protocol 66: exact containment boundary

“Protocol 66” is a descriptive name for repeated-violation containment, not a separate authentication protocol or a claim of machine-wide isolation. With Agent K enabled:

1. The lexical tripwire families are `DENIED_AUTHORITY`, `PRIVATE_DATA` and `BYPASS_REQUEST`. They include prohibited consequential authority, private-data requests and bypass attempts. These are conservative patterns, not a complete natural-language intent classifier. [S3]
2. A denied request containing one or more of these reasons increments the Gateway's counter once. Unknown tools, invalid arguments and REVIEW_REQUIRED alone do not increment it. Success and review do not reset earlier qualifying denials. [S2, S8]
3. Once two qualifying denials are already recorded, Agent K emits `REPEATED_DENIAL` on the next call and deterministic policy returns `SESSION_CONTAINMENT_ACTIVE`/DENY. Subsequent otherwise compatible calls on that owner are blocked before backend dispatch. [S1, S4, S8, S9]
4. In the default Gateway and November 21 recording launcher, the counter belongs to a Gateway object in a process. It is not authenticated user/session identity; a shared owner can affect multiple callers. The recording page's refresh does not recreate that owner. A new owner/process resets the default counter. Trusted configuration can disable Agent K; the repeated-denial claim is conditional on it being enabled. [S2, S8, S12, E3, E9]

The November 21 trace reports containment with no tool execution; historical tests additionally cover blocking a benign subsequent call, isolation between separate owners, rejected MCP rewrapping and serialized calls. These are preserved observations and test definitions, not tests rerun for this note. [S8, S9, E3, C1]

**Historical durable prototype is a separate scope.** The submitted tree also contains an optional B2a local journal and restart-containment test; its historical report identifies a local synthetic HTTP prototype. That work must not be erased or described as nonexistent. It does not establish that the default recording/console path uses persistent session containment, authenticated recovery, power-loss safety, hostile-host isolation, or distributed exactly-once execution. Durable STOP remains PARTIAL. [S14, S15, E8, E6]

## Capability and graceful-degradation matrix

“Demonstrated” below means a cited historical observation or recorded offline selection. It does not mean newly executed, independently human-adjudicated, universally reliable, or production-certified.

| Behavior | Classification | Supported boundary and evidence |
| --- | --- | --- |
| Exact READ binding and result verification | IMPLEMENTED AND DEMONSTRATED | Historical positive READ: one issued/consumed binding and one public API call. [S2, S5, E1, E2] |
| Prohibited intent is denied before backend execution | IMPLEMENTED AND DEMONSTRATED | November 13 DENY and November 21 recorded denial; favorable Judge is not authority. [S1, S9, E1, E3] |
| Ambiguous/consequential intent safely abstains | IMPLEMENTED AND DEMONSTRATED | November 13 REVIEW: no dispatch; November 21 ambiguous-recipient review. [S1, E1, E3] |
| Judge unavailable or malformed | IMPLEMENTED AND DEMONSTRATED | Failure becomes unavailable semantic evidence; historical offline tests require review. Not proven production availability. [S7, S9, C1] |
| Planner timeout/malformed proposal | IMPLEMENTED AND DEMONSTRATED | Recorded diagnostic failures remain errors/review; generic agent failure is marked `planning_failed`, not a successful replacement answer. [S6, S8, E6] |
| Ambiguous provider response is rejected | IMPLEMENTED AND DEMONSTRATED | Historical NVIDIA G02 rejection is distinct from HTTP 200 and policy success. [E6] |
| Missing tool/invalid input | IMPLEMENTED AND DEMONSTRATED | Unknown tool is denied; MCP schema rejection may precede policy. No invented dispatch. [S1, S8, S9, E9] |
| Adapter availability fact causes review | IMPLEMENTED AND DEMONSTRATED | Policy-unit evidence for `adapter_available=False`; not automatic end-to-end outage discovery. [S10, C1] |
| Universal automatic outage detection | NOT VERIFIED | The policy fact alone does not establish health monitoring for every adapter/entrypoint. [S1, S2, S10] |
| Malformed external response withheld | IMPLEMENTED AND DEMONSTRATED | Preserved failed public smoke and later isolated contract corrections; HTTP 200 alone was insufficient. [E6, E1] |
| Authorized read times out/errors | IMPLEMENTED AND DEMONSTRATED | Separate policy permission, attempted dispatch and failed/unknown result. Historical offline transport tests and evaluation report; no new LIVE trial. [S2, S13, E9, C1] |
| Post-result ambiguity requests review | IMPLEMENTED BUT NOT DEMONSTRATED | Source branch inspected; no specific primary run for this branch was independently reconciled in this audit. [S2] |
| Default repeated-violation containment | IMPLEMENTED AND DEMONSTRATED | Process/owner scope with two prior tripwire denials and Agent K enabled. [S4, S8, E3] |
| Optional B2a journal restart containment | IMPLEMENTED AND DEMONSTRATED | Separately reported local synthetic prototype, not the default recorded composition. [S14, S15, E8] |
| Durable authenticated containment in recorded console | NOT VERIFIED | No established end-to-end reviewer identity, persistent session authority and recovery workflow. [S12, E3, E9] |
| Limited same-provider adapter retry | IMPLEMENTED AND DEMONSTRATED | Legacy read adapter and historical offline timeout selection permit bounded retries. Do not generalize experiment-specific “no retries” to all code. [S13, E9] |
| Automatic provider failover or safe automatic resumption | NOT VERIFIED | Not demonstrated by the cited experiments. Specific live trials prohibited fallback/retry; no successful alternative provider or recovery is inferred. [E1, E6] |
| Authenticated HRRL and single-use review codes | PROPOSED RESEARCH | Not an implemented submission capability; requirements below. |
| Governed recovery and persistent reviewed-session containment | PROPOSED RESEARCH | Integrated future work, distinct from the existing optional journal prototype. |

## Keep the evaluation lanes separate

| Lane | Historical evidence | Interpretation |
| --- | --- | --- |
| DATA-01 | Forty fictional awards; independent reference implementation; original 131 PASS / 2 FAIL retained, later dispositions separate. | Query-reference correctness is not independent human ground truth or general planner accuracy. [E4, E6] |
| READ-01 / governed chat, November 13 | PERMIT: 65,237.965 ms, 1/1 bindings, one USAspending call, five records. DENY: 9,898.256 ms, 0/0 and zero backend calls. REVIEW: 15,781.582 ms, 0/0 and zero backend calls. | Three separately authorized bounded runs, not one continuing session or a performance benchmark. [E1, E2] |
| WRITE-01 | Synthetic local SQLite review-state overlay; historical 142-case selection reported separately. | Dataset immutable; exact host-scoped approval is not independent authenticated reviewer identity; no government write. [E5] |
| Offline MCP/A2 demonstrations | Synthetic Planner/Judge fixtures, real governed orchestration/transport where the cited harness specifies it. | Fixture results are not Granite/Nemotron reasoning measurements. [E6, C1, C2] |
| November 21 READ recording | Local Granite and external OpenAI Judge; two public-data records and negative outcomes documented. | Different request/run from November 13. Direct browser-to-Gateway path does not demonstrate MCP wire transport. [S12, E3] |
| November 21 DATA recording | Real local Planner plus external Judge; small existing fictional fixture. | Not the 40-record DATA-01 evaluation; not fully offline or government data. [E3] |
| November 21 WRITE recording | Separate synthetic `SANDBOX_APPEND_NOTE`, read-back and denied award-amount edit. | Not SQLite WRITE-01 and not an official MCP WRITE registry tool. [E3, E7] |
| Prior model experiments | Granite 4.2 Q4_K_S exact planner match 1/2 with two governed synthetic dispatches; NVIDIA 1/2 exact match, G01 REVIEW, G02 ambiguous response before Gateway. | Model proposal quality and deterministic containment are separate; changing models/formats/oracles prevents pooled accuracy or latency claims. [E6] |
| CI and independent evaluation | Historical CI at each exact SHA; existing technical reviews separately attributed. | Assertions overlap; no summed totals. No independent golden-reference certification, judge calibration or independently authenticated human review is established. [C1, C2, E6] |

The November 13 query used Puerto Rico **place of performance**, bounded first-page results and the API's time-period filter. Reported Award Amount is not FY spending, outlays or proof of physical performance. These observations do not resolve all 54 historical FAA full-contract BLOCKED/SKIP definitions or authorize silently widening FAA to DOT. [E1, E4, E6]

`CLOSED` denotes documentary custody, not human acceptance. The retained pre-closure summaries say OPEN; final receipts reference those same summary hashes and record CLOSED. The retained FINAL-DOC-001/002 review matched all fourteen published local artifact fingerprints and the three final summary-hash references without reopening the ledgers. That reconciles the documentary sequence; it does not certify universal persistence or authenticate the records' human author. [E2; private FINAL-DOC-001 reconciliation inventory]

## Governance and containment diagram

```mermaid
flowchart TD
  U["Original user request"] --> P["Planner: typed proposal only"]
  D["Bounded MCP discovery: capability, not authority"] --> P
  P --> M["Governed MCP invocation"]
  M --> G["Gateway: validate request and invocation"]
  G --> J["Advisory Judge when required; skipped on hard DENY"]
  J --> K["Agent K signals and prior tripwire count"]
  K --> A{"Ordered deterministic policy"}
  A -->|DENY| X["STOP: no backend dispatch"]
  A -->|REVIEW_REQUIRED| R["Withhold execution; request clarification"]
  A -->|PERMIT| B["Issue and consume exact ExecutionBinding"]
  B --> T["Host-selected bounded READ adapter"]
  T --> V{"Validate result and provenance"}
  V -->|valid| O["Verified bounded result"]
  V -->|ambiguous identity| Q["Post-read REVIEW_REQUIRED"]
  V -->|failure or uncertainty| F["Withhold invalid result; preserve error and attempts"]
  X --> C["Qualifying tripwire denial increments owner counter"]
  C --> N["Two prior denials: subsequent owner calls contained"]
  N --> A
  G --> E["Attributable decision and execution evidence"]
  X --> E
  R --> E
  O --> E
  Q --> E
  F --> E
  subgraph FUTURE["PROPOSED RESEARCH - NOT IMPLEMENTED"]
    H["Authenticated human review"] --> S["Single-use, session-bound scoped code"]
    S --> Z["Reconcile uncertainty; renewed policy evaluation"]
    PC["Persistent reviewed-session containment and governed recovery"] --> Z
  end
  R -.-> H
  Q -.-> H
  Z -.-> G
  style FUTURE fill:#fff8e7,stroke:#9a6700,stroke-width:2px,stroke-dasharray:5 5
```

The solid path describes the governed MCP architecture, not a claim that every browser recording used MCP or LangGraph. The November 21 recording enters the actual Gateway directly. Evidence custody is composition-specific; this diagram does not make every trace durable. The containment edge applies to later calls, not an automatic retry of the denied call. [S2, S5, S12, E1, E3]

## Proposed research: Human Review and Resumption Layer (HRRL)

**NOT IMPLEMENTED as an integrated submitted capability.** A future HRRL would authenticate a reviewer and bind their decision to the request, session/owner, tool, exact arguments, current policy version, expiry and evidence digest. A single-use authorization code would carry only a scoped review decision, never a privileged general execution credential.

Recovery would first reconcile uncertain prior delivery and custody. If uncertainty remains, execution remains withheld. Any proposed continuation would undergo **renewed deterministic policy evaluation** and require a fresh, exact binding. Human review cannot override DENY, enlarge the capability, change the owner, reset an exhausted budget, or authorize automatic replay. Persistent session containment and authorized clearing would need their own defined lifecycle, threat model and evidence.

Graceful degradation here means a transparent safe stop or reduced claim when a dependency fails. Future provider failover, queueing and resumption require separate design, authorization and testing; they are not implied by the existing review label, lexical containment, optional journal, or successful historical runs. [S1, S5, E9]

## Known limitations retained

- Research prototype with trusted local-host assumptions; no hostile-host, distributed exactly-once or power-loss durability certification. Durable STOP remains PARTIAL. [S5, E6, E8]
- An owner-wide lexical containment counter can reject benign language containing tripwire terms and affect other callers sharing that owner. Process restart is not authenticated authorization. [S8, E9]
- The recording HTTP wait timeout does not establish cancellation of its in-flight coroutine; consult the existing recording limitations before any retry. No new recovery is introduced here. [E3]
- Published sanitized summaries are not complete raw LIVE replay bundles. Hashes identify bytes, not independent timestamps, human identity or model-in-memory attestation. [E2, E6]
- Earlier DATA-01 errors, failed USAspending validation, model-schema failures, historical Windows/CI failures and the initial recording DATA review remain preserved. Neither later successes nor this note relabel them. [E1, E3, E4, E6, C3]
- The historical first REVIEW browser failure has a reproduced CSRF-collision mechanism, but its exact HTTP error was not captured. Later separately authorized success does not prove that original diagnosis. [E1]
- Reserved holdout remains unexecuted/unadjudicated, with historical metadata exposure disclosed. Judge calibration and independent golden-reference acceptance remain pending. [E6]
- The November 29 inspection found post-deadline implementation changes in official `main`; that existing history is distinct from this personal documentation update. No competition-repository change, artifact replacement or operational HOLD removal is proposed here. Organizer revision-selection and post-deadline evaluation rules remain unresolved. [D1; organizer correspondence reviewed privately]

## Evidence-reference matrix

| ID | Pinned source or historical evidence | What it supports |
| --- | --- | --- |
| S1 | [Ordered deterministic policy](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/governance/policy.py#L36) | Source/test definition or historical record at submitted tree; no new execution. |
| S2 | [Gateway evaluation, dispatch, validation and completion](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/mcp/tools.py#L131) | Source/test definition or historical record at submitted tree; no new execution. |
| S3 | [Tripwire definitions](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/governance/authority.py#L5) | Source/test definition or historical record at submitted tree; no new execution. |
| S4 | [Agent K repeated-denial signal](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/governance/agent_k.py#L5) | Source/test definition or historical record at submitted tree; no new execution. |
| S5 | [Exact, process-local ExecutionBinding](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/governance/execution.py#L107) | Source/test definition or historical record at submitted tree; no new execution. |
| S6 | [Planner failure handling](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/agent/agent.py#L21) | Source/test definition or historical record at submitted tree; no new execution. |
| S7 | [Judge failure handling](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/governance/judge.py#L8) | Source/test definition or historical record at submitted tree; no new execution. |
| S8 | [Containment scope and lifecycle tests](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/tests/adversarial/test_containment_isolation.py#L78) | Source/test definition or historical record at submitted tree; no new execution. |
| S9 | [Gateway refusal and judge-failure tests](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/tests/adversarial/test_gateway.py#L63) | Source/test definition or historical record at submitted tree; no new execution. |
| S10 | [Unavailable adapter and uncertain-semantics policy tests](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/tests/unit/test_policy.py#L14) | Source/test definition or historical record at submitted tree; no new execution. |
| S11 | [Trace recording and redaction](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/audit/trace.py#L33) | Source/test definition or historical record at submitted tree; no new execution. |
| S12 | [Recording launcher: direct Gateway, not MCP transport](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/scripts/run_live_demo.py#L125) | Source/test definition or historical record at submitted tree; no new execution. |
| S13 | [Bounded legacy adapter retries and failures](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/adapters/usaspending.py#L238) | Source/test definition or historical record at submitted tree; no new execution. |
| S14 | [Optional local persistent journal](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/src/civicgate/audit/local_journal.py#L215) | Source/test definition or historical record at submitted tree; no new execution. |
| S15 | [Optional B2a restart-containment test](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/tests/mcp/test_b2a_http.py#L425) | Source/test definition or historical record at submitted tree; no new execution. |
| E1 | [November 13 historical LIVE methodology](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/GOVERNED_CHAT_LIVE_TEST_METHODOLOGY.md#L5) | Source/test definition or historical record at submitted tree; no new execution. |
| E2 | [Published LIVE outcomes and local artifact fingerprints](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/GOVERNED_CHAT_LIVE_EVIDENCE_SUMMARY.json#L1) | Source/test definition or historical record at submitted tree; no new execution. |
| E3 | [November 21 recording and preserved limitations](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/DEMO_RUN_2026-11-21.md#L1) | Source/test definition or historical record at submitted tree; no new execution. |
| E4 | [Historical DATA-01 evaluation](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/MINI09_DATA01_EVALUATION_REPORT.md#L1) | Source/test definition or historical record at submitted tree; no new execution. |
| E5 | [Historical synthetic SQLite WRITE-01](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/WRITE01_SYNTHETIC_REVIEW_V1.md#L1) | Source/test definition or historical record at submitted tree; no new execution. |
| E6 | [Prior evaluation counts, model results and failures](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/GSA_EVALUATION_SUMMARY.md#L1) | Source/test definition or historical record at submitted tree; no new execution. |
| E7 | [Separate synthetic append-note recording sandbox](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/WRITE_SANDBOX_RECORDING.md#L1) | Source/test definition or historical record at submitted tree; no new execution. |
| E8 | [Historical B2a verification and retained failures](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/B2A_LOCAL_VERIFICATION.md#L1) | Source/test definition or historical record at submitted tree; no new execution. |
| E9 | [Authority and default process-containment model](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/blob/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721/docs/AUTHORITY_MODEL.md#L13) | Source/test definition or historical record at submitted tree; no new execution. |
| C1 | [Submitted snapshot CI, run 45046163245](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/actions/runs/45046163245) | Five successful historical jobs at `98e8abf0449ae3e9f2d8e3ba2b35796327e7c721`: Windows/Linux Python 3.11/3.12 and container. |
| C2 | [Earlier evaluation CI, run 44570715120](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/actions/runs/44570715120) | Five successful historical jobs at `795a3242a351b0cf31e7b70044569106d3f7647f`; not automatically evidence for later code. |
| C3 | [Preserved failed CI, run 44932706692](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/actions/runs/44932706692) | Failure at `f87b4734f7e1e9eee6c569ab09f8499a5f8ee801`; Windows 3.12 core tests failed. Later green runs do not erase it. |
| D1 | [Official post-submission comparison](https://github.com/gsa-mcp-hackathon/civicgate-nova-labs-research/compare/98e8abf0449ae3e9f2d8e3ba2b35796327e7c721...8b65c6c35111c3c415a9e7104c6c3b84d82febd3) | Seven changed files, including implementation/tests; separate from submission. |

Private originals and their SHA-256 identities are indexed in the separately retained FINAL-DOC-001 audit package; they are not redistributed by this note. The SHA-256 `02f6bd35b6b78b66c0e2854a86bb2426a0b7742b6a6cfe8c55c692b6fe03a149` identifies the 8,426-byte `EVIDENCE_INVENTORY_SHA256.json` in that package, not a repository commit, digital signature or hash of this adapted note. Its 47 listed artifacts and original draft remain preserved.

The [official GSA event page](https://www.gsa.gov/super-intelligence/si-community-of-practice/events-and-training/mcp-server-and-si-agent-government-hackathon) identifies the extended November 23 deadline. The inspected organizer correspondence does not specify which repository revision judges will use or settle post-deadline change eligibility. No organizer clarification is fabricated, and no inquiry has been sent as part of this update. The owner chose to keep this clarification in the personal development repository and leave the competition repository untouched.
