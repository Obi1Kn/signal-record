"""Offline tests. Run with:  python -m unittest discover -s tests   (pytest works too)."""
import json
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from signal_record import engine as E  # noqa: E402
from signal_record import sources  # noqa: E402

FX = json.loads((ROOT / "tests" / "fixtures" / "sample.json").read_text(encoding="utf-8"))
D0 = date(2020, 1, 1)


def day(i):
    return D0 + timedelta(days=i)


class RSI(unittest.TestCase):
    def test_worked_example(self):
        r = E.rsi(FX["rsi_closes"])
        self.assertIsNone(r[13])
        for i, want in FX["rsi_expected"].items():
            self.assertEqual(round(r[int(i)], 1), want)

    def test_only_gains_is_100(self):
        self.assertEqual(E.rsi([float(i) for i in range(20)])[-1], 100.0)

    def test_sma(self):
        self.assertEqual(E.sma([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])


class Episodes(unittest.TestCase):
    def test_needs_more_than_30_quiet_days(self):
        on = {5, 6, 20, 36, 70, 71}  # 20 and 36 are within 30 days of the day before; 70 is 34 days after 36
        self.assertEqual(E.episodes({day(i): i in on for i in range(100)}), [day(5), day(70)])

    def test_gap_boundary(self):
        # a new episode needs the distance to the last true day to be more than 30 days: 31 counts, 30 does not
        self.assertEqual(E.episodes({day(i): i in {1, 32} for i in range(60)}), [day(1), day(32)])
        self.assertEqual(E.episodes({day(i): i in {1, 31} for i in range(60)}), [day(1)])

    def test_condition_true_on_first_day_is_not_counted(self):
        self.assertEqual(E.episodes({day(i): i < 3 or i == 60 for i in range(90)}), [day(60)])


class ForwardReturns(unittest.TestCase):
    def test_share_leaves_out_unfinished_horizons(self):
        p = {day(i): 100.0 + i for i in range(40)}
        r = E.share(p, [day(0), day(5), day(30)], 30)
        self.assertEqual((r["n"], r["up"], r["share"]), (2, 2, 100.0))
        self.assertIsNone(E.share(p, [day(30)], 30)["share"])

    def test_share_values(self):
        p = {day(0): 100.0, day(10): 150.0, day(1): 100.0, day(11): 80.0}
        r = E.share(p, [day(0), day(1)], 10)
        self.assertEqual((r["up"], r["share"], r["best"], r["worst"], r["median"]), (1, 50.0, 50.0, -20.0, 15.0))

    def test_build_ten_signals_finished_days_only(self):
        start = date(2010, 8, 1)
        n = (date(2026, 1, 1) - start).days + 1
        price = {start + timedelta(days=i): 100.0 + (i % 97) * 3 + i * 0.1 for i in range(n)}
        realized = {d: v * 0.9 for d, v in price.items()}
        fear = {d: 5 if d.day == 1 else 95 if d.day == 15 else 50 for d in price if d >= date(2018, 2, 1)}
        r = E.build(price, realized, fear, date(2026, 1, 1))
        self.assertEqual(r["updated"], "2025-12-31")
        self.assertEqual([s["id"] for s in r["signals"]], [s[0] for s in E.SIGNALS])
        for s in r["signals"]:
            self.assertLess(s["to"], "2026-01-01")
            for h in E.HORIZONS:
                self.assertLessEqual(s["after"][str(h)]["n"], len(s["episodes"]))
            for e in s["episodes"]:
                d = date.fromisoformat(e["date"])
                if e["30"] is not None:
                    want = round(100 * (price[d + timedelta(days=30)] / price[d] - 1), 1)
                    self.assertEqual(e["30"], want)

    def test_missing_day_is_an_error(self):
        p = {day(0): 1.0, day(2): 1.0}
        with self.assertRaises(ValueError):
            E.build(p, {}, {}, day(10))


class Sources(unittest.TestCase):
    def test_bitview_parsing(self):
        with mock.patch.object(sources, "_get", return_value=FX["bitview_response"]):
            s = sources.bitview("price_close")
        self.assertEqual(s, {date(2020, 1, 1): 100.0, date(2020, 1, 3): 102.5, date(2020, 1, 4): 103.0})

    def test_fear_greed_parsing(self):
        with mock.patch.object(sources, "_get", return_value=FX["fng_response"]):
            f = sources.fear_greed()
        self.assertEqual(f, {date(2024, 12, 19): 12, date(2024, 12, 18): 91})


if __name__ == "__main__":
    unittest.main()
