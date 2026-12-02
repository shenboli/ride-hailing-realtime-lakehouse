"""Compliance and mock-metric unit tests for ride-hailing-realtime-lakehouse."""

from __future__ import annotations

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from generate_mock_data import compute_call_conversion_rate, generate_orders


class TestLakehouse(unittest.TestCase):
    def test_sql_files_present_and_sanitized(self):
        sql_files = list((ROOT / "sql").rglob("*.sql"))
        # 1 MySQL DDL + 8 ODS + 4 DIM + 4 DWD + 1 DWS + 1 Metrics = 19 SQL files
        self.assertEqual(len(sql_files), 19)
        for path in sql_files:
            txt = path.read_text(encoding="utf-8")
            self.assertNotIn("123" + "456", txt, f"Hardcoded password found in {path}")
            self.assertNotIn("兰智", txt, f"Training institution reference found in {path}")

    def test_mock_orders_and_conversion_rate(self):
        orders = generate_orders(count=50, seed=1)
        self.assertEqual(len(orders), 50)
        res = compute_call_conversion_rate(
            [
                {"order_id": 1, "city": "合肥", "status": 0},
                {"order_id": 2, "city": "合肥", "status": 5},
                {"order_id": 3, "city": "杭州", "status": 1},
                {"order_id": 4, "city": "杭州", "status": 2},
            ]
        )
        self.assertEqual(res["platform_rate"], 0.75)
        self.assertEqual(res["by_city"]["合肥"], 0.5)
        self.assertEqual(res["by_city"]["杭州"], 1.0)


if __name__ == "__main__":
    unittest.main()
