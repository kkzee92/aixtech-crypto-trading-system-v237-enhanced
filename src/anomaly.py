"""Advanced anomaly detection module (educational v237).

Flags unusual price moves, volume spikes, multi-horizon inconsistency, or feed issues.
High scores force RiskGate rejection or size reduction.
"""
from typing import Dict, Any
import numpy as np

class AnomalyDetector:
    def __init__(self, price_z_threshold: float = 3.0, volume_mult: float = 5.0):
        self.price_z_threshold = price_z_threshold
        self.volume_mult = volume_mult

    def score_data(self, market_data: Dict[str, Any]) -> float:
        """Return anomaly score 0.0 (normal) to 1.0 (extreme)."""
        ohlcv = market_data.get("ohlcv", [])
        if len(ohlcv) < 50:
            return 0.6  # insufficient data is anomalous

        closes = np.array([c[4] for c in ohlcv])
        volumes = np.array([c[5] for c in ohlcv])

        # Price z-score of latest return
        returns = np.diff(closes) / closes[:-1]
        if len(returns) > 10:
            z = abs((returns[-1] - np.mean(returns[-20:])) / (np.std(returns[-20:]) + 1e-8))
            price_score = min(1.0, z / self.price_z_threshold)
        else:
            price_score = 0.0

        # Volume spike
        avg_vol = np.mean(volumes[-30:])
        vol_score = min(1.0, volumes[-1] / (avg_vol * self.volume_mult + 1e-8))

        # Multi-horizon inconsistency (simple)
        short_ret = (closes[-1] - closes[-5]) / closes[-5] if len(closes) > 5 else 0
        long_ret = (closes[-1] - closes[-20]) / closes[-20] if len(closes) > 20 else 0
        inconsistency = abs(short_ret - long_ret) * 2
        inc_score = min(1.0, inconsistency)

        return max(price_score, vol_score * 0.7, inc_score * 0.5)
