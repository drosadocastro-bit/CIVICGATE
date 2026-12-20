# CivicGate quick guide for award analysts

Start with the question your briefing needs to answer. For a public award search,
state the record type, the date window, one clear scope, and how many rows you want.
Keep the wording simple so the tool can match it to the filters.

## Ask for a bounded search

**Too broad:** “List public federal contract awards.” Even with dates and a row
limit, this leaves the population of awards unspecified.

**Bounded by place:** “List public federal contract awards in Puerto Rico.”
Use Puerto Rico as the **place of performance**, not the recipient's address.
For the briefing example, set the date window to **2025-01-01 through 2025-02-01**
and the limit to **5**. See the [Puerto Rico briefing walkthrough](PR_AWARD_BRIEFING_DEMO.md).

**Bounded by awarding agency:** “List public federal contract awards for agency
named ‘Fixture Agency’.” Here the scope is the agency that made the award.
If you mean the funding agency, or a particular office and parent department,
say so; do not substitute one scope for another. This demo only supports its
one fictional awarding agency. It does not resolve real agency names.

## If CivicGate asks a follow-up

1. Read the reason. In the agency demo, **REVIEW_REQUIRED / QUERY_TOO_BROAD**
   means the original request did not run: **0 adapter calls**. This is a request
   for a clearer scope, not a request to approve the original search.
2. At **Agency (blank to cancel)**, type only **Fixture Agency**. Pasting the
   question back or supplying an unlisted name asks again without a new
   gateway request or adapter call. A blank line cancels.
3. Check the proposed filters. The clarification should add the agency and
   keep the original dates and limit. The gateway evaluates this as a new
   request. In the demo, it yields **PERMIT**, one synthetic adapter call,
   and **FIXTURE-1**.

[Run the offline agency clarification demo](AGENCY_CLARIFICATION_DEMO.md).
It starts with a scripted broad request; the input box is for the agency,
not a general prompt.

## Write only what the record supports

For the fixture, write “FIXTURE-1 reports an award amount of USD 123.45.”
Keep the award ID and evidence source with the row. An award amount is not
money paid or total spending, and a five-row result is not a complete
inventory. If a search did not execute or the result could not be verified,
do not report “zero awards.”

All data in these walkthroughs are synthetic. No live USAspending service,
credentials, models, or writes are involved.
