"""Offline regression checks. Run from this directory with python3 -B checks.py."""
import csv
import importlib.util
import sys
import unittest
from pathlib import Path


def load(path):
    name = Path(path).stem
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class Tests(unittest.TestCase):
    def test_pulse(self):
        p = load("pulse/pulse.py")
        with open("pulse/bars.csv") as f:
            bars = list(csv.DictReader(f))
        self.assertEqual(next(p.alerts(bars, "TEST"))["relative_volume"], 5.1)
        self.assertEqual(list(p.alerts(bars[1:], "TEST")), [])

    def test_journal(self):
        j = load("trading-journal/review.py")
        with open("trading-journal/demo.csv") as f:
            result = j.review(csv.DictReader(f))
        self.assertEqual(result["max_drawdown"], j.Decimal("12.75"))
        self.assertEqual(result["net"], j.Decimal("11.25"))

    def test_queue(self):
        n = load("news-agent/brief.py")
        self.assertEqual(len(list(n.queue(Path("news-agent/feed.xml").read_text()))),1)

    def test_watch(self):
        t = load("telegram-monitor/watch.py")
        m = {"id":2,"type":"message","text":[{"text":"ABC"}]}
        self.assertEqual(list(t.matches([m,m],["abc"])),[{"id":2,"matches":["abc"]}])

    def test_campaign(self):
        r = load("link-analytics/report.py")
        with open("link-analytics/demo.csv") as f:
            self.assertEqual(r.totals(csv.DictReader(f)), {"weekly":2,"launch":1})

    def test_board(self):
        team = load("ai-team/team.py")
        db = team.open_board(":memory:")
        self.assertRaises(ValueError,team.handoff,db,"bug","approve","owner","early")
        for a,b in [("plan","coordinator"),("build","builder"),("verify","reviewer")]:
            team.handoff(db,"bug",a,b,"sample")
        self.assertRaises(ValueError,team.handoff,db,"bug","approve","builder","early")
        self.assertEqual(team.handoff(db,"bug","approve","owner","checked"),"ready")
        db.close()

    def test_quote(self):
        d = load("tgt-dex/amm.py")
        pool = d.Pool(d.Market(d.TGT,d.USDX),10**10,25*10**9)
        self.assertEqual(d.quote_exact_in(pool,"buy","25",50,0)["amountOut"],"9.960069")
        self.assertRaises(d.QuoteError,d.TGT.parse,"1.0000001")
        self.assertRaises(d.QuoteError,d.quote_exact_in,pool,"sell","9",-1,0)

    def test_units(self):
        tgt = load("tgt-sdk/tgt.py")
        self.assertEqual(tgt.display(1000001),"1.000001")
        self.assertRaises(ValueError,tgt.display,1.1)


if __name__ == "__main__":
    unittest.main()
