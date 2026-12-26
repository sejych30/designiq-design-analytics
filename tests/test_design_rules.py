"""Check rule precedence, independent flags, and exact threshold behaviour."""
import sqlite3
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class TestDesignRules(unittest.TestCase):
    def test_rules(self):
        db=sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
          CREATE TABLE designs_raw(
            design_id TEXT, performance_score INTEGER, brand_colour_match_score INTEGER,
            accessibility_score INTEGER, readability_score INTEGER, platform_fit_score INTEGER,
            design_complexity_score INTEGER, text_density TEXT
          );
          INSERT INTO designs_raw VALUES
          ('healthy', 60,60,60,60,60,79,'Medium'),
          ('multiple', 59,59,59,59,59,80,'High'),
          ('readability', 59,59,60,59,59,80,'High'),
          ('boundary', 60,60,60,60,60,80,'High'),
          ('performance_only', 59,60,60,60,60,79,'Low');
        """)
        db.executescript((ROOT/"sql/06_validated_design_model.sql").read_text())
        actual=db.execute("SELECT design_id,issue_count,issue_detected,priority_level,design_risk_level FROM validated_designs ORDER BY design_id").fetchall()
        self.assertEqual(actual,[
          ('boundary',2,'High text density','Medium','Medium Risk'),
          ('healthy',0,'No major issue','Low','Low Risk'),
          ('multiple',7,'Low accessibility','High','High Risk'),
          ('performance_only',1,'Low performance','Low','Low Risk'),
          ('readability',6,'Low readability','High','High Risk'),
        ])

if __name__=="__main__":
    unittest.main()
