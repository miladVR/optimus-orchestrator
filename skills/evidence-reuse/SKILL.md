---
name: evidence-reuse
description: Reuse previous validated task-specific tool choices without repeat benchmarking; detect scope, version, permission and availability changes.
---
# Evidence reuse
Match exact task, input/output contract, version, environment and evidence. Check live availability and compatibility; use `python -m core choose TASK --available ID --compatible ID` only after both checks. No routine rebenchmark for unchanged compatible scope. Retest material changes or failed acceptance, and distinguish historical/component-only findings. A new capability with no evidence is provisional until validated. Never publish private records or equate an old result with current access. The public registry starts with no cached choices; users can maintain their own local copy.
