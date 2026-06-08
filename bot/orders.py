"""Order management layer – builds on BinanceFuturesClient."""

from bot.client import BinanceFuturesClient


class OrderManager:
    def __init__(self, client: BinanceFuturesClient, logger):
        self.client = client
        self.logger = logger

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        stop_price: float | None = None,
    ) -> dict:
        parts = [f"Placing {side} {order_type} order: {quantity} {symbol}"]
        if price is not None:
            parts.append(f" @ {price}")
        if stop_price is not None:
            parts.append(f" (stop: {stop_price})")
        self.logger.info("".join(parts))

        response = self.client.place_order(symbol, side, order_type, quantity, price, stop_price)

        status = response.get("status", "")
        order_id = response.get("orderId", "N/A")

        if status in ("NEW", "FILLED", "PARTIALLY_FILLED"):
            self.logger.info(f"Order {order_id} placed successfully (status={status}).")
        else:
            self.logger.warning(f"Order {order_id} returned unexpected status={status}.")

        return response
