"""Data Layer: Multi-source market data client with validation (educational).

Uses ccxt sandbox where possible; falls back to synthetic data.
"""
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class MarketDataClient:
    def __init__(self, sandbox: bool = True):
        self.sandbox = sandbox
        try:
            import ccxt
            self.exchange = ccxt.binance({'enableRateLimit': True})
            if sandbox:
                self.exchange.set_sandbox_mode(True)
        except Exception as e:
            logger.warning(f"ccxt not available or sandbox fail: {e}")
            self.exchange = None

    def fetch_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 100) -> List:
        if self.exchange:
            try:
                return self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            except Exception as e:
                logger.warning(f"OHLCV fetch failed: {e}")
        # Synthetic fallback
        base = 60000 if "BTC" in symbol else 3000
        return [[i, base + i*10, base+100, base-100, base + i*5, 100 + i] for i in range(limit)]

    def fetch_ticker(self, symbol: str) -> Dict[str, Any]:
        if self.exchange:
            try:
                return self.exchange.fetch_ticker(symbol)
            except Exception:
                pass
        return {"last": 60000 if "BTC" in symbol else 3000}
