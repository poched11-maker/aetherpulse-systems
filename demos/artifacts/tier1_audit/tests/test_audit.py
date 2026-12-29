from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class AuditDryRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = (ROOT / "AUDIT_REPORT.md").read_text(encoding="utf-8").casefold()
        cls.patch = (ROOT / "PATCH_NOTES.md").read_text(encoding="utf-8").casefold()

    def test_report_covers_lookahead_and_bar_timing(self):
        self.assertIn("future bar", self.report)
        self.assertIn("next bar's open", self.report)
        self.assertIn("bars[t + 1].close", self.report)

    def test_report_covers_friction_and_risk_limits(self):
        self.assertIn("fees, spread, and slippage", self.report)
        self.assertIn("daily loss", self.report)

    def test_report_covers_session_concentration_and_limits(self):
        self.assertIn("session concentration is not measured", self.report)
        self.assertIn("concentration cannot be calculated", self.report)
        self.assertIn("does not assess profitability", self.report)
        self.assertIn("future-truncation", self.patch)


if __name__ == "__main__":
    unittest.main()
