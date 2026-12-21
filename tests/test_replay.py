import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import replay as model

class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scores, cls.rows = model.build()

    def test_seed_is_reproducible(self):
        self.assertEqual(self.scores, model.build()[0])
        self.assertNotEqual(self.scores, model.build(model.SEED+1)[0])

    def test_published_results_match_source(self):
        self.assertEqual(self.scores, json.loads((model.ROOT/"results/scorecard.json").read_text()))

    def test_row_volume_and_options_share_baseline(self):
        self.assertEqual(len(self.rows), 1920)
        for s, scores in self.scores.items():
            for p, totals in scores.items():
                self.assertEqual((totals["scheduled"],totals["critical"]),(160,80))
                rows=[r for r in self.rows if r["scenario"]==s and r["policy"]==p]
                self.assertEqual(sum(r["base"]>r["due"] for r in rows), scores["baseline"]["late"])

    def test_recommendation_changes_with_condition(self):
        self.assertEqual({p:model.recommend(x,400) for p,x in self.scores.items()},
                         {"handoff":"warn","transient":"retry","shared-source":"upstream"})

    def test_budget_cut_keeps_no_change(self):
        for x in self.scores.values():
            self.assertEqual(model.recommend(x,200),"baseline")

    def test_sql_reconciles_row_level_with_python(self):
        for s, totals in self.scores.items():
            for p, v in totals.items():
                rs=[r for r in self.rows if r["scenario"]==s and r["policy"]==p]
                self.assertEqual(v["late"],sum(r["final"]>r["due"] for r in rs))
                self.assertEqual(v["manual_minutes"],sum(r["minutes"] for r in rs))
                self.assertEqual(v["critical_avoided"],sum(
                    r["critical"] and r["base"]>r["due"]>=r["final"] for r in rs))

    def test_exact_deadline_is_not_late(self):
        row=dict(critical=True,due=100,base=101,final=100,action="warning",minutes=7)
        self.assertEqual(model.measure([row])["critical_late"],0)
        self.assertEqual(model.measure([row])["critical_avoided"],1)

    def test_warning_capacity(self):
        for s in self.scores:
            for day in range(1,21):
                warnings=[r for r in self.rows if r["scenario"]==s and r["day"]==day and
                          r["action"]=="warning"]
                self.assertLessEqual(len(warnings),2)
                self.assertTrue(all(r["lead"]==45 for r in warnings))

    def test_warning_does_not_clear_hard_block(self):
        records=[r for r in self.rows if r["run"]=="D01-01" and r["action"]=="warning"]
        self.assertEqual(len(records),3)
        self.assertTrue(all(r["base"]==r["final"] and r["final"]>r["due"] for r in records))

    def test_no_retry_when_not_safe_or_too_late(self):
        for r in self.rows:
            if r["action"]=="one safe retry":
                self.assertTrue(r["safe"] and r["kind"]=="transient" and r["final"]<=r["due"])

    def test_upstream_fix_is_scoped(self):
        for r in self.rows:
            if r["policy"]=="upstream" and r["final"]!=r["base"]:
                self.assertEqual(r["family"],"feeder-17")

    def test_every_row_retains_its_due_time_and_candidate_does_not_worsen_modelled_result(self):
        for r in self.rows:
            self.assertLessEqual(r["final"],r["base"])
            self.assertEqual(r["due"],245+(int(r["run"][-2:])-1)*12)

if __name__=="__main__":
    unittest.main()
