import unittest

from bot import BotConfig, MockBroker, OrderIntent, PaperExecutionBot, RiskRejected, sample_intent


class PaperBotTests(unittest.TestCase):
    def setUp(self):
        self.broker = MockBroker()
        self.bot = PaperExecutionBot(BotConfig(paper_mode=True, max_quantity=0.5, max_open_positions=2, daily_loss_limit=100), self.broker)

    def test_only_paper_mode_can_start(self):
        with self.assertRaisesRegex(RiskRejected, "refuses live mode"):
            PaperExecutionBot(BotConfig(paper_mode=False))

    def test_valid_order_reaches_only_mock_broker(self):
        result = self.bot.submit(sample_intent())
        self.assertEqual(result["status"], "paper_filled")
        self.assertEqual(result["adapter"], "MockBroker")
        self.assertEqual(len(self.broker.orders), 1)

    def test_duplicate_id_and_oversize_are_rejected(self):
        self.bot.submit(sample_intent())
        with self.assertRaisesRegex(RiskRejected, "duplicate"):
            self.bot.submit(sample_intent())
        with self.assertRaisesRegex(RiskRejected, "position limit"):
            self.bot.submit(sample_intent("demo-002", quantity=0.75))
        self.assertEqual(len(self.broker.orders), 1)

    def test_stop_must_be_on_protective_side(self):
        bad = OrderIntent("bad-stop", "SYNTH/USDT", "buy", 0.25, 100.0, 101.0)
        with self.assertRaisesRegex(RiskRejected, "stop must be below"):
            self.bot.submit(bad)

    def test_daily_loss_limit_halts_new_orders(self):
        self.bot.record_realized_pnl(-100.0)
        with self.assertRaisesRegex(RiskRejected, "daily loss limit"):
            self.bot.submit(sample_intent("after-halt"))
        self.assertEqual(self.broker.orders, [])

    def test_max_open_positions_is_enforced(self):
        self.bot.submit(sample_intent("one"))
        self.bot.submit(OrderIntent("two", "SYNTH2/USDT", "buy", 0.25, 50.0, 49.0))
        with self.assertRaisesRegex(RiskRejected, "maximum open positions"):
            self.bot.submit(OrderIntent("three", "SYNTH3/USDT", "buy", 0.25, 25.0, 24.0))


if __name__ == "__main__":
    unittest.main()
