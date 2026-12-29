"""Paper-only order guard example backed by an in-memory mock broker."""

from __future__ import annotations

from dataclasses import dataclass, asdict


class RiskRejected(ValueError):
    """Raised when an order violates a configured safety limit."""


@dataclass(frozen=True)
class BotConfig:
    paper_mode: bool = True
    max_quantity: float = 0.5
    max_open_positions: int = 2
    daily_loss_limit: float = 100.0


@dataclass(frozen=True)
class OrderIntent:
    client_order_id: str
    symbol: str
    side: str
    quantity: float
    reference_price: float
    stop_price: float


class MockBroker:
    """In-memory broker substitute. It cannot connect to a network."""

    def __init__(self) -> None:
        self.orders: list[dict[str, object]] = []
        self.open_symbols: set[str] = set()

    def submit(self, intent: OrderIntent) -> dict[str, object]:
        result = {**asdict(intent), "status": "paper_filled", "adapter": "MockBroker"}
        self.orders.append(result)
        self.open_symbols.add(intent.symbol)
        return result


class PaperExecutionBot:
    def __init__(self, config: BotConfig = BotConfig(), broker: MockBroker | None = None) -> None:
        if not config.paper_mode:
            raise RiskRejected("this sample refuses live mode")
        if config.max_quantity <= 0 or config.max_open_positions <= 0 or config.daily_loss_limit <= 0:
            raise ValueError("risk limits must be positive")
        self.config = config
        self.broker = broker or MockBroker()
        self.daily_realized_pnl = 0.0
        self._seen_order_ids: set[str] = set()

    def submit(self, intent: OrderIntent) -> dict[str, object]:
        if self.daily_realized_pnl <= -self.config.daily_loss_limit:
            raise RiskRejected("daily loss limit reached; trading halted")
        if not intent.client_order_id.strip() or intent.client_order_id in self._seen_order_ids:
            raise RiskRejected("missing or duplicate client order id")
        if not intent.symbol.strip() or intent.side not in {"buy", "sell"}:
            raise RiskRejected("symbol or side is invalid")
        if intent.quantity <= 0 or intent.quantity > self.config.max_quantity:
            raise RiskRejected("quantity is outside the configured position limit")
        if intent.reference_price <= 0 or intent.stop_price <= 0:
            raise RiskRejected("prices must be positive")
        if intent.side == "buy" and intent.stop_price >= intent.reference_price:
            raise RiskRejected("buy stop must be below the reference price")
        if intent.side == "sell" and intent.stop_price <= intent.reference_price:
            raise RiskRejected("sell stop must be above the reference price")
        if intent.symbol not in self.broker.open_symbols and len(self.broker.open_symbols) >= self.config.max_open_positions:
            raise RiskRejected("maximum open positions reached")
        result = self.broker.submit(intent)
        self._seen_order_ids.add(intent.client_order_id)
        return result

    def record_realized_pnl(self, amount: float) -> None:
        self.daily_realized_pnl += amount


def sample_intent(order_id: str = "demo-001", *, quantity: float = 0.25) -> OrderIntent:
    return OrderIntent(order_id, "SYNTH/USDT", "buy", quantity, 100.0, 98.5)
