---
name: workflow-qa
description: Validate stage handoffs and final artifacts, track actual resource use, and replan only unfinished stages.
---
# Workflow QA
Define observable acceptance checks before execution. At each handoff, verify output, format, completeness, correctness and sensitivity. Record only actual time/spend when measurable, not planning bounds as facts. Preserve validated outputs, subtract actual spend from remaining budgets, and replan unfinished stages if necessary. Stop on security/privacy/quality gate failure, finish safe portions and report precise limitations. Verify final artifact opens, runs or is usable. Keep private data out of public issues, logs and PRs.
