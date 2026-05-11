"""
client.py
---------
Thin wrapper around python-binance Client, scoped to Binance Futures Testnet.

Responsibilities:
- Load API credentials from .env (via python-dotenv)
- Validate that both credentials are present before making any network call
- Expose a single verified Client instance to the rest of the application

The wrapper intentionally does NOT catch exceptions from the Client constructor
(e.g., network errors on initial handshake) — those propagate to the caller,
which owns the error-handling responsibility.
"""

from __future__ import annotations
import os

from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv

from bot.logging_config import logger

# Load .env from the project root (one directory above bot/)
_ENV_PATH = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(dotenv_path=_ENV_PATH)

# Binance Futures Testnet base URL (USDT-M)
_FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


class BinanceClientWrapper:
    """
    Initialises and holds a single python-binance Client configured for
    the USDT-M Futures Testnet.

    Usage:
        wrapper = BinanceClientWrapper()
        client  = wrapper.client
    """

    def __init__(self) -> None:
        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

        if not api_key:
            raise EnvironmentError(
                "BINANCE_API_KEY is not set. "
                "Please copy .env.example to .env and add your testnet credentials."
            )
        if not api_secret:
            raise EnvironmentError(
                "BINANCE_API_SECRET is not set. "
                "Please copy .env.example to .env and add your testnet credentials."
            )

        logger.debug("Initialising Binance Futures Testnet client.")
        self.client = Client(api_key, api_secret, testnet=True)

        # Explicitly lock to the USDT-M Futures Testnet endpoint
        self.client.FUTURES_URL = _FUTURES_TESTNET_URL
        logger.debug("Binance client ready. FUTURES_URL=%s", _FUTURES_TESTNET_URL)

    def get_client(self) -> Client:
        """Return the underlying python-binance Client."""
        return self.client
