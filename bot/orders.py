"""
orders.py
---------
Order placement logic for Binance Futures Testnet (USDT-M).

Design decisions:
- OrderManager is a class (not bare functions) so dependencies (client, logger)
  are injected once and reused across multiple orders in the same session.
- Returns a typed tuple (success: bool, payload: dict | str) so the CLI layer
  never needs to catch exceptions itself — all Binance errors are handled here.
- For MARKET orders, a follow-up status fetch is performed after a short delay
  so the caller receives the real avgPrice and FILLED status, not the initial
  'NEW' snapshot that the create-order response contains.
"""

from __future__ import annotations

import time
from typing import Tuple, Union

from binance.client import Client
from binance.exceptions import BinanceAPIException

from bot.client import BinanceClientWrapper
from bot.logging_config import logger

# Seconds to wait before re-fetching a MARKET order's final status
_MARKET_STATUS_DELAY = 1.5
# How many re-fetch retries before giving up and returning the initial response
_MARKET_STATUS_RETRIES = 3


class OrderManager:
    """
    Places and tracks orders on Binance Futures Testnet.

    Attributes:
        client (Client): Authenticated python-binance Futures Testnet client.
    """

    def __init__(self) -> None:
        wrapper = BinanceClientWrapper()
        self.client: Client = wrapper.get_client()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
    ) -> Tuple[bool, Union[dict, str]]:
        """
        Place a MARKET or LIMIT order.

        Args:
            symbol     : Trading pair, e.g. 'BTCUSDT'.
            side       : 'BUY' or 'SELL'.
            order_type : 'MARKET' or 'LIMIT'.
            quantity   : Positive float; already validated by validators.py.
            price      : Required for LIMIT; ignored for MARKET.

        Returns:
            (True, response_dict)  on success.
            (False, error_message) on any failure.
        """
        log_tag = f"{order_type} {side} {quantity} {symbol}"
        if price is not None:
            log_tag += f" @ {price}"

        logger.info("ORDER REQUEST: %s", log_tag)

        try:
            params: dict = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
            }

            if order_type == "LIMIT":
                if price is None:
                    raise ValueError("Price is required for LIMIT orders.")
                params["price"] = price
                params["timeInForce"] = "GTC"   # Good Till Cancelled

            response: dict = self.client.futures_create_order(**params)
            order_id = response.get("orderId")
            status = response.get("status", "UNKNOWN")

            logger.info(
                "ORDER PLACED: id=%s symbol=%s type=%s side=%s status=%s",
                order_id, symbol, order_type, side, status,
            )

            # For MARKET orders, poll until FILLED (or timeout)
            if order_type == "MARKET":
                response = self._await_fill(symbol, order_id, response)

            logger.info(
                "ORDER FINAL: id=%s status=%s executedQty=%s avgPrice=%s",
                order_id,
                response.get("status"),
                response.get("executedQty"),
                response.get("avgPrice"),
            )
            return True, response

        except BinanceAPIException as exc:
            logger.error(
                "ORDER FAILED [BinanceAPI]: code=%s message=%s",
                exc.code,
                exc.message,
            )
            return False, f"Binance API Error ({exc.code}): {exc.message}"

        except ValueError as exc:
            logger.error("ORDER FAILED [Validation]: %s", exc)
            return False, str(exc)

        except Exception as exc:            # pylint: disable=broad-except
            logger.exception("ORDER FAILED [Unexpected]: %s", exc)
            return False, f"Unexpected error: {exc}"

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _await_fill(self, symbol: str, order_id: int, initial: dict) -> dict:
        """
        Poll the order status until it is FILLED or retries are exhausted.

        Returns the most up-to-date order dict available.
        """
        for attempt in range(1, _MARKET_STATUS_RETRIES + 1):
            time.sleep(_MARKET_STATUS_DELAY)
            try:
                updated = self.client.futures_get_order(
                    symbol=symbol, orderId=order_id
                )
                status = updated.get("status", "")
                logger.debug(
                    "_await_fill attempt=%d id=%s status=%s avgPrice=%s",
                    attempt,
                    order_id,
                    status,
                    updated.get("avgPrice"),
                )
                if status == "FILLED":
                    return updated
            except BinanceAPIException as exc:
                logger.warning(
                    "_await_fill query failed (attempt %d): code=%s %s",
                    attempt,
                    exc.code,
                    exc.message,
                )
            except Exception as exc:        # pylint: disable=broad-except
                logger.warning("_await_fill unexpected error (attempt %d): %s", attempt, exc)

        # Return the initial response if we couldn't confirm fill in time
        logger.warning("_await_fill: order %s did not reach FILLED within retries.", order_id)
        return initial
