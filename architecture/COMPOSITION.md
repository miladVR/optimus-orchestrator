# Composition and evaluation
Optimus is a pure Python planner, not a tool executor or model provider. It selects one candidate per DAG stage, checks handoff formats, hard quality/reliability floors, privacy, budgets and serial deadline. Objective weights: balanced 60/30/10; quality_first 75/15/10; cost_first 55/35/10 (quality/resource/time). Resource units are separate explicit numeric budgets. The reliability floor uses a conservative union bound, not independence assumptions. Exact optimization is only within supplied bounded candidates and a complete search. All measured bounds are the caller's responsibility.

## Specification
Run `python -m core compose examples/composition-demo.json`. The example has synthetic numbers and fictional candidates, not benchmark evidence. Copy it to `private/mission.json` and replace stages/candidates with real evidence and tool IDs from a locally maintained registry. Required project fields: budget mapping, max_serial_ms, stages; optional profile, min_project_quality, min_project_reliability, max_search_nodes. Each stage has id, task, depends_on, data_class, candidates, and optional required_output, allowed_locations, external_data_authorized, min_quality, min_reliability and weight. Each candidate has id, tool_id, task, version, location, available, compatible, permissions_verified, safety_verified, quote_verified, evidence_kind, evidence_ref, metric_source, cost_upper, quality_floor, reliability_floor, duration_upper_ms, output, accepts (dependency ID -> allowed output tokens). Set scope_verified for scoped evidence. Cached evidence must match task, version, tool and reference. Nonpublic data defaults local; downstream data cannot be downgraded. Synthetic evidence requires demo=true; provisional evidence requires allow_provisional=true. Do not mark any gate true without actual verification. A plan never authorizes execution.

## Ranking
CSV columns: mode,engine,version,source,run,matched,expected,elapsed_ms,peak_summed_RSS_MiB,safe,ok. Use at least three fixtures and matching trials; safe and ok are binary. `python -m core rank private/trials.csv` calculates scores. Never compare unrelated tasks. Store real evidence privately; the public directory is unverified by default.

## Checkpoints
Validate before execution and after each stage. Separate estimated and observed usage. Remove completed stages when replanning, preserve validated external inputs and handoffs, subtract actual consumption and elapsed time from remaining budgets. Stop when critical gates cannot be met. Bounded search does not guarantee global optimum when incomplete.

## Private registry setup
Copy registry/*.json into private/registry/ and set OPTIMUS_DATA_DIR=private before invoking the CLI. Add a reviewed catalog entry and task choice record with task, preferred, alternatives, decision, versions, evidence, scope and limitations. Do not create a ranked record without scoped tests. An example shape (illustrative placeholders, not real evidence):
```json
{"task":"example.task","preferred":"Example/tool","alternatives":[],"decision":"ranked","versions":{"Example/tool":"1.0"},"evidence":"private verified evidence reference","scope":"exact input/output and environment","limitations":"state untested cases"}
```
