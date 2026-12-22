"""Pass and fail cases for gates 1 through 5."""

import unittest
from test_agents import case
from src.schemas import Account
from src.agents.manager import synthesize
from src.gates import reports, consensus, math, risk, execution


class Gates(unittest.TestCase):
    def setUp(self):
        self.s, self.c, self.r = case()
        self.a = Account()
        self.m = synthesize(self.r, self.c, self.a, {}, self.s.prices.spread)

    def test_reports(self):
        reports.check(self.r, self.c)
        with self.assertRaises(ValueError):
            reports.check({}, self.c)
        with self.assertRaises(ValueError):
            reports.check(self.r, self.c.model_copy(update={"confidence": 1}))

    def test_consensus(self):
        consensus.check(self.m, self.r, self.c, {})
        with self.assertRaises(ValueError):
            consensus.check(
                self.m.model_copy(update={"agreement": 0.1}), self.r, self.c, {}
            )

    def test_math(self):
        math.check(self.m, self.s, self.a, self.c, lambda *a: None)
        with self.assertRaises(ValueError):
            math.check(
                self.m,
                self.s,
                self.a,
                self.c.model_copy(update={"rr": 4}),
                lambda *a: None,
            )

    def test_risk(self):
        risk.check(self.m, self.s, self.a, self.c)
        for k, v in dict(
            minutes=60,
            spread=0.1,
            volatility=0.00001,
            usd_pct=0.00001,
            real_bp=0.00001,
            max_oz=1,
            daily_loss=0.00001,
            drawdown=0.00001,
            exposure=10,
            var_limit=0.01,
            risk=0.00001,
        ).items():
            with self.subTest(limit=k), self.assertRaises(ValueError):
                risk.check(self.m, self.s, self.a, self.c.model_copy(update={k: v}))
        with self.assertRaises(ValueError):
            risk.check(self.m.model_copy(update={"stop": 0}), self.s, self.a, self.c)

    def test_execution(self):
        self.assertEqual(execution.check(self.m, self.c, False, str), str(self.m))
        for live, ok in ((True, True), (True, False), (False, False)):
            with self.assertRaises(ValueError):
                execution.check(
                    self.m,
                    self.c.model_copy(
                        update={"live_enabled": live, "require_approval": True}
                    ),
                    ok,
                    str,
                )
