<p align="center">
  <img src="assets/optimus-icon.png" alt="Optimus Orchestrator emblem" width="180" />
</p>

# Optimus Orchestrator v2
**Evidence-driven AI skill orchestration, with quality, cost and privacy gates.**

Stop trying every tool for every project. Optimus helps an AI agent decide which tools are appropriate, compose compatible steps, and validate outcomes instead of assuming that a stored ranking grants access.

[فارسی](README.fa.md) · [Architecture](architecture/COMPOSITION.md) · [Security](SECURITY.md) · [Contribute](CONTRIBUTING.md)

## Quick start
Python 3.10+; standard library only, no API key or paid service needed for the planner.
```bash
git clone https://github.com/miladVR/optimus-orchestrator.git
cd optimus-orchestrator
python -m core compose examples/composition-demo.json
python -m core compose examples/composition-demo.json --profile quality_first
python -m unittest discover -s tests
```
The demo is entirely synthetic. Compare planned candidate chains, budget, quality and rejection reasons. No external invocation or spending occurs.

## Use with an AI coding agent
Open this repository as a workspace, then ask:
> Optimus, build an educational explainer on a topic of my choice. Read AGENTS.md and skills/optimus-orchestrator/SKILL.md; select the smallest effective authorized tool chain and deliver verified artifacts.

Compatible skill-aware clients can import the original SKILL.md folders using their own skill installation mechanism. Alternatively point an agent at the files directly. Access to external providers must be configured independently; the repository does not install, redistribute or grant access to their tools.

## How it works
```mermaid
flowchart LR
 A[Goal and constraints] --> B[Scoped evidence]
 B --> C[Dependency-aware Composer]
 C --> D[Authorized agent execution]
 D --> E[QA and checkpoints]
 E -->|Replan remaining work| C
 E --> F[Verified deliverable]
```

| Feature | Implementation |
| --- | --- |
| Composition | Budgeted DAG, hard gates, compatible handoffs, candidate alternatives |
| Evidence | Task-scoped choices; no invented measurements |
| Ranking | 50/20/20/10 correctness / completion / speed / memory |
| Safety | No automatic tool calls, no spend authorization, no personal data required |
| Skills | Four original reusable agent instruction files |
| Catalog | 121 entries including synthetic fixtures and external references; not installed or tested claims |

The three profiles prioritize quality, resource efficiency or a balanced mix. Real provider costs, quality, access and compatibility must be verified by users. Directory references are not external code, endorsements, licenses or subscriptions. The initial public cached registry is intentionally empty; add your own reviewed evidence locally.

## Candidate skills awaiting evaluation
The [January 2027 candidate intake](docs/candidates/2027-01-01-skill-intake.md) lists 30 public skill/tool repositories, including one existing reference. All newly added references are pending testing, unranked and uninstalled. They are not automatically approved for execution.

## Keep your own evidence private
```bash
mkdir -p private/registry
cp registry/*.json private/registry/
OPTIMUS_DATA_DIR=private python -m core list
```
Edit only the private copies of the registry files; use the same environment variable for `choose` and `compose`. On PowerShell set `$env:OPTIMUS_DATA_DIR = "private"`. The directory is ignored, not a security guarantee: inspect commits before sharing. The template for a task-choice record is in the architecture guide.

## Project status
Early public edition (v2 architecture preview). Python planner and test fixtures run locally; agent-guided execution depends on your environment. No hosted service, automatic execution engine, paid subscription, or guaranteed token savings.

If this helps you build more reliable agent workflows, **star the repository** and share a reproducible example. Issues and PRs welcome. MIT license applies to original project material; third-party tools retain their own terms.

[SEO Recovery & Optimization](docs/candidates/seo-recovery/SKILL.md): independent 20-step draft workflow, benchmark pending.

[Copy.ai](docs/candidates/copy-ai.md): commercial GTM service reference; testing and access pending.
