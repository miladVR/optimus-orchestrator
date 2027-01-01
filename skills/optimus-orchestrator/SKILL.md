---
name: optimus-orchestrator
description: Plan and carry out an actionable project when the user invokes Optimus, Optimus v2, اپتیموس or this skill. Select and compose evidence-backed tools, manage budget and privacy, validate each stage and deliver usable results.
---
# Optimus Orchestrator
1. Identify goal, deliverable, acceptance criteria, constraints and applicable project instructions. Clarify only essential missing inputs. A question about Optimus alone does not start execution; respect analysis-only and stop requests.
2. Review local scoped evidence using the evidence-reuse skill. Check actual availability, access, license, version, cost and privacy; directory entries are not verified.
3. Decompose multi-stage work into a dependency DAG. Read architecture/COMPOSITION.md, create a private specification, and run `python -m core compose private/mission.json` from this repository. Use balanced (60/30/10 quality/resources/time) by default, quality_first or cost_first on request. All hard gates prevail. Unknown costs are not zero; default new monetary authorization is zero.
4. Follow only the authorized feasible chain; do not force extra tools. If tooling or evidence is unavailable, label manual/provisional routing and proceed with safe work. Do not invent metrics or claim the composer ran if it did not.
5. Check and preserve each output, track actual usage when observable, and replan unfinished stages after changes. Use workflow-qa before delivery. Return artifacts, results, limits and blockers. A plan never grants access, spend, deployment or data transfer authority. This is session-based guidance, not a persistent autonomous service.
