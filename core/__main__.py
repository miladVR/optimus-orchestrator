import argparse,json,csv
from .planner import plan,read,choose
from .rank import rank
from .composer import compose
p=argparse.ArgumentParser(description="Optimus evidence-based planner")
s=p.add_subparsers(dest="action",required=True)
l=s.add_parser("list");l.add_argument("--status")
a=s.add_parser("plan");a.add_argument("mission");a.add_argument("--route");a.add_argument("--available",action="append",default=[])
c=s.add_parser("choose");c.add_argument("task");c.add_argument("--available",action="append",default=[]);c.add_argument("--compatible",action="append",default=[]);c.add_argument("--inputs-validated",action="store_true")
r=s.add_parser("rank");r.add_argument("csv");r.add_argument("--historical",action="store_true")
m=s.add_parser("compose");m.add_argument("spec");m.add_argument("--profile",choices=["balanced","quality_first","cost_first"])
x=p.parse_args()
if x.action=="plan":out=plan(x.mission,x.available,x.route)
elif x.action=="choose":out=choose(x.task,x.available,x.compatible,x.inputs_validated)
elif x.action=="compose":
    try:
        with open(x.spec,encoding="utf-8") as f: spec=json.load(f)
        if x.profile: spec["profile"]=x.profile
        out=compose(spec)
    except (ValueError, OSError) as e: p.error(str(e))
elif x.action=="rank":
    with open(x.csv,encoding="utf-8-sig") as f:out=rank(csv.DictReader(f),x.historical)
else:out=[e for e in read("registry/catalog.json")["entries"] if not x.status or e["status"]==x.status]
print(json.dumps(out,ensure_ascii=False,indent=2))
