import json
import os
import subprocess
import sys
import unittest
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "plugins", "freelancer-skills", "skills", "price-quote", "scripts", "quote.py")
sys.path.insert(0, os.path.dirname(SCRIPT))
import quote  # noqa: E402

D = Decimal


class QuoteMath(unittest.TestCase):
    def test_hourly_with_buffer_fee_fx_and_schedule(self):
        q = quote.build_quote(tasks=[("Design", D(12)), ("Build", D(20))], costs=[("Hosting", D(60))],
                              rate=D(25), buffer=D(15), platform="upwork", fee=D(10),
                              split=quote.parse_split("50,50"), fx=D(280), local="PKR")
        # 32h * 1.15 = 36.8h * 25 = 920 + 60 = 980
        self.assertEqual(q["billable_hours"], 36.8)
        self.assertEqual(q["price_to_client"], 980.0)
        self.assertEqual(q["platform_fee"], 98.0)
        self.assertEqual(q["you_receive"], 882.0)
        self.assertEqual(q["local"]["you_receive"], 246960.0)
        self.assertEqual([p["amount"] for p in q["payment_schedule"]], [490.0, 490.0])
        # pass-through cost is paid out: (882 - 60) / 36.8h
        self.assertEqual(q["you_keep_after_costs"], 822.0)
        self.assertEqual(q["effective_hourly"], 22.34)
        self.assertEqual(q["local"]["you_keep_after_costs"], 230160.0)
        self.assertEqual(q["notes"][-1][:14], "Local amount i")

    def test_effective_rate_skipped_with_fixed_price_work(self):
        q = quote.build_quote(tasks=[("Build", D(10))], fixed=[("Logo", D(100))], rate=D(20))
        self.assertEqual(q["price_to_client"], 300.0)
        self.assertIsNone(q["effective_hourly"])
        self.assertEqual(q["pass_through_costs"], 0.0)

    def test_upwork_without_fee_assumes_10_and_says_so(self):
        q = quote.build_quote(fixed=[("Logo", D(100))], platform="upwork")
        self.assertEqual(q["platform_fee_percent"], 10.0)
        self.assertIn("0-15%", q["notes"][0])

    def test_fiverr_is_20_percent(self):
        q = quote.build_quote(fixed=[("Gig", D(50))], platform="fiverr")
        self.assertEqual(q["you_receive"], 40.0)

    def test_target_net(self):
        q = quote.build_quote(target_net=D(500), platform="fiverr", round_to=D(5))
        # 500 / 0.8 = 625
        self.assertEqual(q["price_to_client"], 625.0)
        self.assertEqual(q["you_receive"], 500.0)
        q = quote.build_quote(target_net=D(500), platform="upwork", fee=D(12), round_to=D(5))
        # 500 / 0.88 = 568.18 -> 570
        self.assertEqual(q["price_to_client"], 570.0)
        self.assertGreaterEqual(q["you_receive"], 500.0)

    def test_rounding_and_uneven_split(self):
        q = quote.build_quote(fixed=[("A", D("1001"))], round_to=D(50), split=quote.parse_split("30,40,30"))
        self.assertEqual(q["price_to_client"], 1050.0)
        self.assertEqual([p["amount"] for p in q["payment_schedule"]], [315.0, 420.0, 315.0])
        q = quote.build_quote(fixed=[("A", D("100"))], split=quote.parse_split("33,33,34"))
        self.assertEqual(sum(p["amount"] for p in q["payment_schedule"]), 100.0)

    def test_errors(self):
        with self.assertRaises(ValueError):
            quote.build_quote(tasks=[("A", D(1))])  # no rate
        with self.assertRaises(ValueError):
            quote.build_quote()
        with self.assertRaises(ValueError):
            quote.parse_split("50,40")
        with self.assertRaises(ValueError):
            quote.parse_pair("Design 12", "--task")
        with self.assertRaises(ValueError):
            quote.build_quote(fixed=[("A", D(1))], fee=D(100))
        self.assertEqual(quote.parse_pair("Fix: login: bug:2.5", "--task"), ("Fix: login: bug", D("2.5")))


class QuoteCli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True, encoding="utf-8")

    def test_json_and_markdown(self):
        r = self.run_cli("--rate", "20", "--task", "Build:10", "--platform", "fiverr")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["you_receive"], 160.0)
        md = self.run_cli("--rate", "20", "--task", "Build:10", "--md", "--fx", "280", "--local", "PKR").stdout
        self.assertIn("| **Total to client** | 10 | **USD 200** |", md)
        self.assertIn("about PKR 56,000", md)

    def test_bad_input_exit_code(self):
        r = self.run_cli("--task", "Build:10")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--rate is required", json.loads(r.stderr)["error"])


if __name__ == "__main__":
    unittest.main()
