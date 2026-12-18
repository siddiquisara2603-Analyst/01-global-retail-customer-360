"""Run with python -m unittest discover -s tests -v."""
import unittest
import tempfile
import shutil
from pathlib import Path
import pandas as pd
from common import run
from project import CONFIG, generate, prepare, analyze, verify

ROOT = Path(__file__).resolve().parents[1]
class ProjectTests(unittest.TestCase):
    def test_data_quality_and_reconciliation(self):
        f, d = generate()
        a, r, audit = prepare(f, d)
        self.assertEqual(len(f), len(a) + len(r))
        self.assertGreater(len(a), 100)
        self.assertEqual(len(r), 2)
        self.assertTrue(r.quality_reason.str.len().gt(0).all())
        self.assertEqual(len(a), a[CONFIG["key"]].nunique())
        self.assertGreater(int(audit.failed_rows.sum()), 0)
    def test_pipeline_and_sql_reconciliation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT/"sql", root/"sql")
            shutil.copy(ROOT/"dashboard_template.html",root)
            a,r,audit,sql = run(root,CONFIG,generate,prepare,analyze)
            self.assertEqual(int(sql.loc[0,"valid_rows"]),len(a))
            metrics, series, reports=analyze(a)
            self.assertGreater(len(metrics), 2)
            self.assertFalse(series.empty)
            self.assertTrue((root/"outputs/dashboard.html").exists())
            self.assertTrue((root/"outputs/analytics.sqlite").exists())
            verify(self,a,sql,reports)
            a2,r2,_,sql2 = run(root,CONFIG,generate,prepare,analyze)
            self.assertEqual(len(a2),len(a))
            self.assertEqual(len(r2),len(r))
            pd.testing.assert_frame_equal(sql,sql2)
    def test_all_filtered_views(self):
        f,d=generate()
        a,_,_=prepare(f,d)
        for _,group in a.groupby(CONFIG["filter"]):
            metrics,series,reports=analyze(group)
            self.assertTrue(all(m["value"] is not None for m in metrics))
            self.assertFalse(series.empty)
            self.assertTrue(reports)
if __name__ == "__main__":
    unittest.main()
