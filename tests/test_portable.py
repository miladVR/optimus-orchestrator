import unittest
from core.planner import plan, choose, read
from core.rank import rank

class Portable(unittest.TestCase):
    def test_registry(self):
        d=read("registry/catalog.json"); ids=[e["id"] for e in d["entries"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(ids),d["catalog_count"])
        self.assertTrue(all(e["availability"]=="unknown" and e["score"] is None for e in d["entries"]))
    def test_routes(self):
        for r in read("workflows/routes.json"):
            p=plan("test",route=r)
            self.assertFalse(p["execution_authorized"])
            self.assertTrue(all(s["provisional_choice"] is None for s in p["stages"]))
    def test_no_cached_private_data(self):
        self.assertEqual(choose("unknown")["status"],"no_tested_scope")
    def test_directory_not_verified(self):
        r=plan("PDF",["External/pdfplumber"])
        self.assertIsNone(r["stages"][0]["provisional_choice"])
    def test_rank(self):
        def rows(name,t,safe=1):
            return [dict(mode="demo",engine=name,version="1",source=str(i),run="1",matched=100,expected=100,elapsed_ms=t,peak_summed_RSS_MiB=5,safe=safe,ok=1) for i in range(3)]
        self.assertEqual(rank(rows("slow",10)+rows("fast",1))["demo"]["decision"],"fast@1")
        self.assertEqual(rank(rows("unsafe",1,0))["demo"]["decision"],"blocked")
    def test_private_registry_override(self):
        import os, tempfile, json
        from pathlib import Path
        from unittest.mock import patch
        from core.composer import read_evidence
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/"registry"; r.mkdir()
            record={"task":"fixture.task","preferred":"fixture","alternatives":[],"decision":"ranked","versions":{"fixture":"1"},"evidence":"synthetic test"}
            (r/"task_choices.json").write_text(json.dumps({"entries":[record]}))
            with patch.dict(os.environ,{"OPTIMUS_DATA_DIR":d}):
                self.assertEqual(choose("fixture.task",["fixture"],["fixture"])["selected"],"fixture")
                self.assertIn("fixture.task",read_evidence())
