import copy
import json
import unittest
from pathlib import Path
from core.composer import compose

CAT = {"a":{"status":"tested_scope"},"b":{"status":"tested_scope"},"bad":{"status":"blocked"}}

def candidate(id="a", task="work", output="text.v1", cost=0, q=95, t=10, accepts=None, **kw):
    return dict(id=id,tool_id=id if id in CAT else "a",task=task,output=output,
                cost_upper={"usd":cost,"credits":0},quality_floor=q,reliability_floor=.99,
                duration_upper_ms=t,accepts=accepts or {},version="1",location="local",
                available=True,compatible=True,permissions_verified=True,safety_verified=True,
                quote_verified=True,evidence_kind="scoped",evidence_ref="fixture",scope_verified=True,
                metric_source="test fixture") | kw

def stage(id="s", deps=None, choices=None, **kw):
    return dict(id=id,task="work",data_class="public",depends_on=deps or [],
                candidates=choices or [candidate()]) | kw

def spec(stages=None, **kw):
    return dict(budget={"usd":1,"credits":3},max_serial_ms=100,
                stages=stages or [stage()]) | kw

class Composition(unittest.TestCase):
    def runplan(self,s=None,ev=None):
        return compose(s or spec(), CAT, ev or {})
    def test_basic(self):
        r=self.runplan();self.assertEqual(r["status"],"planned")
        self.assertTrue(r["optimal_within_supplied_candidates"])
        self.assertFalse(r["execution_authorized"])
    def test_global_handoff_trap(self):
        stages=[stage("s",choices=[candidate(output="bad"),candidate("b",cost=.2)]),
                stage("next",["s"],[candidate(accepts={"s":["text.v1"]})])]
        r=self.runplan(spec(stages));self.assertEqual(r["selected"]["steps"][0]["candidate"],"b")
    def test_global_budget(self):
        stages=[stage("s",choices=[candidate(cost=.6)]),
                stage("next",["s"],[candidate(cost=.6,accepts={"s":["text.v1"]})])]
        self.assertEqual(self.runplan(spec(stages))["status"],"infeasible")
    def test_multiresource_budget(self):
        self.assertEqual(self.runplan(spec([stage(choices=[candidate(cost_upper={"usd":0,"credits":4})])]))["status"],"blocked")
    def test_unknown_cost(self):
        self.assertEqual(self.runplan(spec([stage(choices=[candidate(cost_upper={"usd":0})])]))["status"],"blocked")
    def test_bad_numeric(self):
        for v in (-1,float("nan"),float("inf"),True,None):
            self.assertEqual(self.runplan(spec([stage(choices=[candidate(cost=v)])]))["status"],"blocked")
    def test_quality_and_reliability(self):
        for c in (candidate(q=89),candidate(reliability_floor=.8)):
            self.assertEqual(self.runplan(spec([stage(choices=[c])]))["status"],"blocked")
    def test_project_floor(self):
        self.assertEqual(self.runplan(spec(min_project_quality=96))["status"],"infeasible")
    def test_unavailable(self):
        for flag in ("available","compatible","permissions_verified","safety_verified","quote_verified","scope_verified"):
            self.assertEqual(self.runplan(spec([stage(choices=[candidate(**{flag:False})])]))["status"],"blocked")
    def test_registry_blocked(self):
        self.assertEqual(self.runplan(spec([stage(choices=[candidate("bad")])]))["status"],"blocked")
    def test_cache(self):
        ev={"work":{"decision":"ranked","preferred":"a","alternatives":[],"versions":{"a":"1"},"evidence":"fixture"}}
        c=candidate(evidence_kind="cached")
        self.assertEqual(self.runplan(spec([stage(choices=[c])]),ev)["status"],"planned")
        for patch in ({"version":"2"},{"evidence_ref":"wrong"}):
            self.assertEqual(self.runplan(spec([stage(choices=[c|patch])]),ev)["status"],"blocked")
        for d in ("historical","component_only","blocked","requires_input_validation"):
            ev["work"]["decision"]=d
            self.assertEqual(self.runplan(spec([stage(choices=[c])]),ev)["status"],"blocked")
    def test_sensitive(self):
        st=stage(choices=[candidate(location="external")],data_class="confidential",allowed_locations=["external"])
        self.assertEqual(self.runplan(spec([st]))["status"],"blocked")
        st["external_data_authorized"]=True
        self.assertEqual(self.runplan(spec([st]))["status"],"planned")
    def test_privacy_downgrade(self):
        with self.assertRaises(ValueError):
            self.runplan(spec([stage("s",data_class="internal"),stage("t",["s"])]))
    def test_bad_dag(self):
        for ss in ([stage("s",["t"]),stage("t",["s"])],[stage("s",["missing"])]):
            with self.assertRaises(ValueError): self.runplan(spec(ss))
    def test_dag_critical_path(self):
        r=self.runplan(spec([stage("s"),stage("t")]));self.assertEqual(r["selected"]["serial_ms"],20)
        self.assertEqual(r["selected"]["critical_path_ms"],10)
        self.assertEqual(self.runplan(spec([stage("s"),stage("t")],max_serial_ms=15))["status"],"infeasible")
    def test_search_limit(self):
        r=self.runplan(spec(max_search_nodes=1));self.assertEqual(r["status"],"search_limit")
        self.assertFalse(r["optimal_within_supplied_candidates"])
    def test_decimal_budget(self):
        r=self.runplan(spec([stage("s",choices=[candidate(cost=.1)]),stage("t",choices=[candidate(cost=.2)])],budget={"usd":.3,"credits":0}))
        self.assertEqual(r["selected"]["cost"]["usd"],.3)
    def test_locked(self):
        r=self.runplan(spec([stage(choices=[candidate(),candidate("b",cost=.2)],locked_candidate="b")]))
        self.assertEqual(r["selected"]["steps"][0]["candidate"],"b")
    def test_provisional_and_synthetic(self):
        for kind,flag in [("provisional","allow_provisional"),("synthetic","demo")]:
            s=spec([stage(choices=[candidate(evidence_kind=kind)])])
            self.assertEqual(self.runplan(s)["status"],"blocked")
            self.assertEqual(self.runplan(s|{flag:True})["status"],"planned")
    def test_required_output(self):
        self.assertEqual(self.runplan(spec([stage(required_output="pdf.v1")]))["status"],"blocked")
    def test_demo_profiles(self):
        p=Path(__file__).resolve().parents[1]/"examples/composition-demo.json"
        s=json.loads(p.read_text());bal=compose(s);hi=compose(s|{"profile":"quality_first"})
        self.assertEqual(bal["status"],"planned");self.assertEqual(hi["status"],"planned")
        self.assertGreater(hi["selected"]["quality"],bal["selected"]["quality"])
        self.assertGreater(hi["selected"]["cost"]["usd"],bal["selected"]["cost"]["usd"])
        self.assertFalse(hi["execution_authorized"])

if __name__=="__main__": unittest.main()
