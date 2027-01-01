"""Budget-constrained DAG composition. Pure planning; never executes tools."""
from decimal import Decimal, InvalidOperation
from collections import Counter
from pathlib import Path
import json
import os

PROFILES = {"balanced": (60, 30, 10), "quality_first": (75, 15, 10), "cost_first": (55, 35, 10)}
CLASSES = {"public": 0, "internal": 1, "confidential": 2, "restricted": 3}
ROOT = Path(__file__).resolve().parents[1]

def num(value, label, low=0, high=None):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label}: numeric value required")
    try: v = Decimal(str(value))
    except (InvalidOperation, ValueError): raise ValueError(f"{label}: invalid number")
    if not v.is_finite() or v < low or (v > (high if high is not None else Decimal("1e15"))):
        raise ValueError(f"{label}: outside range")
    return v

def finite_output(v):
    if isinstance(v, Decimal): return float(v)
    if isinstance(v, dict): return {k: finite_output(x) for k,x in v.items()}
    if isinstance(v, (list,tuple)): return [finite_output(x) for x in v]
    return v

def registry_root():
    return Path(os.environ["OPTIMUS_DATA_DIR"]).expanduser() if os.environ.get("OPTIMUS_DATA_DIR") else ROOT

def read_catalog():
    return {e["id"]:e for e in json.loads((registry_root()/"registry/catalog.json").read_text(encoding="utf-8"))["entries"]}

def read_evidence():
    return {e["task"]:e for e in json.loads((registry_root()/"registry/task_choices.json").read_text(encoding="utf-8"))["entries"]}

def topo(stages):
    if not isinstance(stages, list) or not stages or len(stages)>30:
        raise ValueError("1–30 stages required")
    ids = [s.get("id") for s in stages]
    if any(not isinstance(x,str) or not x for x in ids) or len(set(ids)) != len(ids):
        raise ValueError("stage IDs must be unique non-empty strings")
    known=set(ids); ordered=[]; done=set()
    for s in stages:
        deps=s.get("depends_on",[])
        if not isinstance(deps,list) or len(set(deps))!=len(deps) or not set(deps)<=known or s["id"] in deps:
            raise ValueError("unknown, duplicate or self dependency")
    while len(ordered)<len(stages):
        ready=[s for s in stages if s["id"] not in done and set(s.get("depends_on",[]))<=done]
        if not ready: raise ValueError("cyclic dependency")
        for s in ready: ordered.append(s);done.add(s["id"])
    return ordered

def compose(spec, catalog=None, evidence=None):
    """Select one vetted implementation per DAG stage; return nondominated alternatives.
    Numeric inputs are caller-verified planning bounds, not benchmark-derived predictions.
    """
    if not isinstance(spec,dict): raise ValueError("project must be an object")
    catalog=read_catalog() if catalog is None else catalog
    evidence=read_evidence() if evidence is None else evidence
    demo=spec.get("demo") is True
    provisional=spec.get("allow_provisional") is True
    budget_raw=spec.get("budget")
    if not isinstance(budget_raw,dict) or not budget_raw or any(not isinstance(k,str) or not k for k in budget_raw):
        raise ValueError("explicit nonempty resource budget required (e.g. usd: 0)")
    budget={k:num(v,"budget."+k) for k,v in budget_raw.items()}
    deadline=num(spec.get("max_serial_ms"),"max_serial_ms",1)
    profile=spec.get("profile","balanced")
    if profile not in PROFILES: raise ValueError("unknown profile")
    weights=PROFILES[profile]
    min_project_quality=num(spec.get("min_project_quality",90),"min_project_quality",0,100)
    min_project_reliability=num(spec.get("min_project_reliability",0),"min_project_reliability",0,1)
    limit=spec.get("max_search_nodes",10000)
    if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=50000:
        raise ValueError("max_search_nodes must be integer 1–50000")
    stages=topo(spec.get("stages"))
    options={}; exclusions={}; stage_by_id={s["id"]:s for s in stages}; total_weight=Decimal(0)
    for s in stages:
        sid=s["id"]; deps=s.get("depends_on",[])
        task=s.get("task")
        if not isinstance(task,str) or not task: raise ValueError(f"{sid}: task required")
        data=s.get("data_class")
        if data not in CLASSES: raise ValueError(f"{sid}: data_class required")
        if any(CLASSES.get(stage_by_id[d].get("data_class"),99)>CLASSES[data] for d in deps):
            raise ValueError(f"{sid}: downstream data classification cannot be lowered")
        minq=num(s.get("min_quality",90),sid+".min_quality",0,100)
        minr=num(s.get("min_reliability",0.9),sid+".min_reliability",0,1)
        w=num(s.get("weight",1),sid+".weight",Decimal("0.000001"))
        total_weight+=w
        candidates=s.get("candidates")
        if not isinstance(candidates,list) or not candidates or len(candidates)>25:
            raise ValueError(f"{sid}: 1–25 candidates required")
        cids=[c.get("id") for c in candidates]
        if any(not isinstance(x,str) or not x for x in cids) or len(set(cids))!=len(cids):
            raise ValueError(f"{sid}: unique nonempty candidate ids required")
        allowed=s.get("allowed_locations",["local"] if data!="public" else ["local","external"])
        if not isinstance(allowed,list) or not allowed or not set(allowed)<={"local","external"}:
            raise ValueError(f"{sid}: invalid allowed_locations")
        valid=[]; rejected=[]
        for c in candidates:
            cid=c.get("id"); tool=c.get("tool_id")
            reasons=[]
            if not isinstance(cid,str) or not cid: raise ValueError(f"{sid}: candidate id required")
            if tool not in catalog: reasons.append("unknown_tool")
            elif catalog[tool].get("status")=="blocked": reasons.append("registry_blocked")
            for key in ("available","compatible","permissions_verified","safety_verified","quote_verified"):
                if c.get(key) is not True: reasons.append(key+"_not_verified")
            if c.get("task")!=task: reasons.append("wrong_task_contract")
            if c.get("location") not in allowed: reasons.append("location_not_allowed")
            if c.get("location")=="external" and data!="public" and s.get("external_data_authorized") is not True:
                reasons.append("external_sensitive_data_not_authorized")
            ev=c.get("evidence_kind")
            ref=c.get("evidence_ref")
            if not isinstance(ref,str) or not ref.strip(): reasons.append("missing_evidence_ref")
            if not isinstance(c.get("metric_source"),str) or not c["metric_source"].strip(): reasons.append("missing_metric_source")
            history=evidence.get(task)
            if history and history["decision"]=="blocked": reasons.append("task_blocked_by_evidence")
            if history and history["decision"]=="requires_input_validation" and s.get("inputs_validated") is not True:
                reasons.append("input_validation_required")
            if ev=="cached":
                if not history or tool not in [history["preferred"]]+history["alternatives"]:
                    reasons.append("no_matching_cached_evidence")
                elif history["decision"] in {"blocked","historical","component_only"}:
                    reasons.append("cached_evidence_not_ready")
                elif c.get("version")!=history.get("versions",{}).get(tool):
                    reasons.append("cached_version_mismatch")
                elif c.get("evidence_ref")!=history.get("evidence"):
                    reasons.append("cached_source_mismatch")
            elif ev=="scoped":
                if c.get("scope_verified") is not True: reasons.append("scope_not_verified")
            elif ev=="provisional":
                if not provisional: reasons.append("provisional_not_allowed")
            elif ev=="synthetic":
                if not demo: reasons.append("synthetic_only")
            else: reasons.append("unknown_evidence_kind")
            if not isinstance(c.get("version"),str) or not c["version"].strip(): reasons.append("version_unknown")
            costs=c.get("cost_upper")
            if not isinstance(costs,dict) or set(costs)!=set(budget):
                reasons.append("unknown_or_unbudgeted_resource_cost")
            try:
                cost={k:num(v,f"{sid}.{cid}.{k}") for k,v in costs.items()} if isinstance(costs,dict) else {}
                q=num(c.get("quality_floor"),"quality_floor",0,100)
                r=num(c.get("reliability_floor"),"reliability_floor",0,1)
                t=num(c.get("duration_upper_ms"),"duration_upper_ms",1)
                if q<minq: reasons.append("quality_below_floor")
                if r<minr: reasons.append("reliability_below_floor")
                if any(cost.get(k,Decimal(0))>v for k,v in budget.items()): reasons.append("individual_budget_exceeded")
                if t>deadline: reasons.append("individual_deadline_exceeded")
            except ValueError:
                reasons.append("missing_or_invalid_metric");cost={};q=r=t=Decimal(0)
            accepts=c.get("accepts",{})
            if not isinstance(accepts,dict) or set(accepts)!=set(deps) or any(not isinstance(v,list) or not v or any(not isinstance(x,str) or not x for x in v) for v in accepts.values()):
                reasons.append("dependency_contract_missing")
            if not isinstance(c.get("output"),str) or not c["output"]: reasons.append("output_contract_missing")
            if s.get("required_output") and c.get("output")!=s["required_output"]: reasons.append("wrong_required_output")
            if s.get("locked_candidate") is not None and cid!=s["locked_candidate"]: reasons.append("not_locked_choice")
            if reasons: rejected.append({"candidate":cid,"tool_id":tool,"reasons":sorted(set(reasons))});continue
            valid.append({**c,"_cost":cost,"_q":q,"_r":r,"_t":t,"_weight":w})
        options[sid]=valid;exclusions[sid]=rejected
    base={"name":spec.get("name","unnamed"),"profile":profile,"weights":{"quality":weights[0],"cost":weights[1],"time":weights[2]},
          "budget":budget,"max_serial_ms":deadline,"demo":demo,"execution_authorized":False,
          "stage_order":[s["id"] for s in stages],"exclusions":exclusions,
          "disclaimer":"Planning bounds supplied by caller; not measured prices, guarantees or execution authority. Quality is scope-specific."}
    empty=[sid for sid,v in options.items() if not v]
    if empty: return finite_output({**base,"status":"blocked","blocked_stages":empty,"selected":None,"alternatives":[],"complete_search":True})
    frontier=[];nodes=0;truncated=False;frontier_truncated=False;pruned=Counter()
    zero={k:Decimal(0) for k in budget}

    def dominates(a,b):
        vals=[a["quality"]>=b["quality"],a["reliability_bound"]>=b["reliability_bound"],a["serial_ms"]<=b["serial_ms"]]
        vals.extend(a["cost"][k]<=b["cost"][k] for k in budget)
        strict=a["quality"]>b["quality"] or a["reliability_bound"]>b["reliability_bound"] or a["serial_ms"]<b["serial_ms"] or any(a["cost"][k]<b["cost"][k] for k in budget)
        return all(vals) and strict

    def key(x):
        return (-x["score"],-x["quality"],-x["reliability_bound"],x["serial_ms"],tuple(x["cost"][k] for k in budget),tuple(y["candidate"] for y in x["steps"]))

    def visit(i, chosen, spend, serial, quality_sum, fail_sum, finishes):
        nonlocal nodes,truncated,frontier_truncated
        if nodes>=limit: truncated=True;return
        nodes+=1
        if i==len(stages):
            q=quality_sum/total_weight; rel=max(Decimal(0),1-fail_sum)
            if q<min_project_quality or rel<min_project_reliability: pruned["project_quality_or_reliability"]+=1;return
            cost_fraction=sum((spend[k]/v if v else Decimal(0) for k,v in budget.items()),Decimal(0))/len(budget)
            utility=(weights[0]*q/100 + weights[1]*(1-cost_fraction)+weights[2]*(1-serial/deadline))
            row={"quality":q,"reliability_bound":rel,"serial_ms":serial,"critical_path_ms":max(finishes.values()),"cost":dict(spend),"score":utility,
                 "steps":[{"stage":s["id"],"task":s["task"],"depends_on":s.get("depends_on",[]),"candidate":chosen[s["id"]]["id"],"tool_id":chosen[s["id"]]["tool_id"],"version":chosen[s["id"]]["version"],"output":chosen[s["id"]]["output"],"cost_upper":chosen[s["id"]]["_cost"],"quality_floor":chosen[s["id"]]["_q"],"duration_upper_ms":chosen[s["id"]]["_t"],"evidence_kind":chosen[s["id"]]["evidence_kind"],"evidence_ref":chosen[s["id"]]["evidence_ref"],"metric_source":chosen[s["id"]]["metric_source"]} for s in stages]}
            if any(dominates(p,row) for p in frontier): return
            frontier[:]=[p for p in frontier if not dominates(row,p)]
            # Bound memory and retain the best objective even if Pareto display is capped.
            frontier.append(row)
            if len(frontier)>256:
                frontier.sort(key=key);del frontier[256:];frontier_truncated=True
            return
        s=stages[i];sid=s["id"];deps=s.get("depends_on",[])
        for c in options[sid]:
            if truncated: return
            if any(chosen[d]["output"] not in c["accepts"][d] for d in deps): pruned["incompatible_handoff"]+=1;continue
            next_spend={k:spend[k]+c["_cost"][k] for k in budget}
            if any(next_spend[k]>v for k,v in budget.items()):pruned["total_budget"]+=1;continue
            next_time=serial+c["_t"]
            if next_time>deadline:pruned["serial_deadline"]+=1;continue
            chosen[sid]=c;finishes[sid]=max((finishes[d] for d in deps),default=Decimal(0))+c["_t"]
            visit(i+1,chosen,next_spend,next_time,quality_sum+c["_q"]*c["_weight"],fail_sum+(1-c["_r"]),finishes)
            del chosen[sid];del finishes[sid]
    visit(0,{},zero,Decimal(0),Decimal(0),Decimal(0),{})
    frontier.sort(key=key)
    return finite_output({**base,"status":("search_limit" if truncated else "planned" if frontier else "infeasible"),"complete_search":not truncated,
        "nodes_examined":nodes,"pruned":dict(pruned),"pareto_retained":len(frontier),"pareto_complete":not truncated and not frontier_truncated,"selected":frontier[0] if frontier else None,
        "alternatives":frontier[1:5],"optimal_within_supplied_candidates":bool(frontier and not truncated)})
