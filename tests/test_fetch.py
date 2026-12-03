"""Tests for Yahoo chart parsing and FRED observation filtering (offline)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from output import drop_weekends, range_of  # noqa: E402
from sources.yahoo import parse_yahoo_chart  # noqa: E402


def _fred_points(payload: dict) -> list[dict]:
    """Mirror the filtering in sources.fred.fred_observations for offline testing."""
    points = []
    for obs in payload["observations"]:
        val = obs.get("value")
        if val in (None, ".", ""):
            continue
        points.append({"date": obs["date"], "value": float(val)})
    return points


class ParseYahooChartTest(unittest.TestCase):
    def test_prefers_adjclose(self) -> None:
        payload = {
            "chart": {
                "result": [
                    {
                        "timestamp": [1700000000, 1700086400, 1700172800],
                        "indicators": {
                            "quote": [{"close": [100.0, None, 102.0]}],
                            "adjclose": [{"adjclose": [99.0, 101.0, None]}],
                        },
                    }
                ],
                "error": None,
            }
        }
        self.assertEqual(
            parse_yahoo_chart(payload),
            [
                {"date": "2023-11-14", "value": 99.0},
                {"date": "2023-11-15", "value": 101.0},
                {"date": "2023-11-16", "value": 102.0},
            ],
        )

    def test_skips_missing_bars(self) -> None:
        payload = {
            "chart": {
                "result": [
                    {
                        "timestamp": [1700000000, 1700086400],
                        "indicators": {
                            "quote": [{"close": [None, 101.0]}],
                            "adjclose": [{"adjclose": [None, None]}],
                        },
                    }
                ],
                "error": None,
            }
        }
        points = parse_yahoo_chart(payload)
        self.assertEqual(len(points), 1)
        self.assertEqual(points[0]["value"], 101.0)

    def test_error_payload_raises(self) -> None:
        with self.assertRaises(RuntimeError):
            parse_yahoo_chart({"chart": {"result": [None], "error": {"code": "Not Found"}}})


class FredFilterTest(unittest.TestCase):
    def test_skips_missing_values(self) -> None:
        payload = {
            "observations": [
                {"date": "2020-01-01", "value": "1.5"},
                {"date": "2020-01-02", "value": "."},
                {"date": "2020-01-03", "value": ""},
                {"date": "2020-01-04", "value": "1.7"},
            ]
        }
        self.assertEqual(
            _fred_points(payload),
            [
                {"date": "2020-01-01", "value": 1.5},
                {"date": "2020-01-04", "value": 1.7},
            ],
        )

    def test_drop_weekends(self) -> None:
        points = [
            {"date": "2026-11-27", "value": 1.0},  # Fri
            {"date": "2026-11-28", "value": 1.1},  # Sat
            {"date": "2026-11-29", "value": 1.2},  # Sun
            {"date": "2026-11-30", "value": 1.3},  # Mon
        ]
        self.assertEqual(
            [p["date"] for p in drop_weekends(points)],
            ["2026-11-27", "2026-11-30"],
        )

    def test_range_of(self) -> None:
        self.assertEqual(
            range_of([{"date": "2020-01-01", "value": 1.0}, {"date": "2020-02-01", "value": 2.0}]),
            ("2020-01-01", "2020-02-01"),
        )
        self.assertEqual(range_of([]), (None, None))


if __name__ == "__main__":
    unittest.main()
