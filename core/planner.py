"""Read-only planning. Availability supplied by caller after live check, never assumed."""
import json
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(path):
    base=Path(os.environ["OPTIMUS_DATA_DIR"]).expanduser() if path.startswith("registry/") and os.environ.get("OPTIMUS_DATA_DIR") else ROOT
    return json.loads((base/path).read_text(encoding="utf-8"))
def plan(mission, available=(), route=None):
    if not isinstance(mission,str) or not mission.strip(): raise ValueError("mission required")
    routes=read("workflows/routes.json")
    catalog={r["id"]:r for r in read("registry/catalog.json")["entries"]}
    if route is not None and route not in routes: raise ValueError("unknown route")
    if route is None:
        text=mission.casefold()
        matches={k:sum(1 for w in r["keywords"] if w.casefold() in text) for k,r in routes.items()}
        best=max(matches.values(),default=0)
        winners=[k for k,v in matches.items() if v==best and v>0]
        if len(winners)!=1:return {"mission":mission,"status":"needs_classification","candidate_routes":winners,"execution_authorized":False}
        route=winners[0]
    avail=set(available)
    stages=[]
    for stage in routes[route]["stages"]:
        candidates=[]
        for ident in stage["candidates"]:
            e=catalog[ident]
            ready=ident in avail and e["status"] not in {"blocked"}
            candidates.append({"id":ident,"name":e["name"],"evidence_status":e["status"],"live_available":ident in avail,"eligible_for_review":ready,"evidence":e["evidence"]})
        # Only choose a scoped trial candidate; no cross-task numerical ranking.
        verified=[c for c in candidates if c["eligible_for_review"] and c["evidence_status"]=="tested_scope"]
        stages.append({"task":stage["task"],"provisional_choice":verified[0]["id"] if verified else None,"candidates":candidates,"gate":"confirm task-specific safety, cost, version and acceptance before execution"})
    return {"mission":mission,"route":route,"status":"provisional_plan","execution_authorized":False,"stages":stages,"validation":["confirm expected output", "check permissions and cost", "verify results with independent evidence", "archive sanitized outcome"]}

def choose(task, available=(), compatible=(), inputs_validated=False):
    """Read cached scope-specific evidence. Caller affirms availability and version/contract compatibility."""
    records={x["task"]:x for x in read("registry/task_choices.json")["entries"]}
    r=records.get(task)
    if r is None:
        return {"task":task,"status":"no_tested_scope","selected":None,"execution_authorized":False}
    a=set(available);c=set(compatible)
    ordered=[x for x in [r["preferred"]]+r["alternatives"] if x]
    candidate=next((x for x in ordered if x in a and x in c),None)
    status="needs_availability_or_compatibility_check"
    if r["decision"]=="blocked":status="blocked";candidate=None
    elif r["decision"] in {"historical","component_only"}:status="limited_evidence_review";candidate=None
    elif r["decision"]=="requires_input_validation" and not inputs_validated:status="requires_input_validation";candidate=None
    elif candidate:status="reuse_scoped_evidence"
    return {**r,"selected":candidate,"status":status,"execution_authorized":False}
