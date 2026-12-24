"""Risk Gate: Mandatory deterministic risk controls (educational v237).

Enforces position limits, daily loss, kill switches, asset-class specific rules, and anomaly integration.
Never allows execution without explicit approval. Includes disclosure trail stub.
"""
from dataclasses import dataclass
from typing import Tuple, Dict, Any
import os
import hashlib
import hmac
import json
from datetime import datetime

@dataclass
class ProposedTrade:
    symbol: str
    side: str  # "buy" or "sell"
    size: float  # base asset quantity
    price: float
    asset_class: str = "spot"
    confidence: float = 0.0
    reason: str = ""

@dataclass
class PortfolioState:
    equity: float
    daily_pnl: float
    positions: Dict[str, float] = None

    def __post_init__(self):
        if self.positions is None:
            self.positions = {}

class RiskGate:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.max_position_pct = self.config.get("max_position_pct", 0.05)  # 5%
        self.max_daily_loss_pct = self.config.get("max_daily_loss_pct", 0.02)  # 2%
        self.kill_switch_file = self.config.get("kill_switch_file", "/tmp/trading_kill_switch")
        self.audit_secret = self.config.get("audit_secret", "edu-secret-change-me").encode()

    def is_kill_switch_active(self) -> bool:
        return os.path.exists(self.kill_switch_file)

    def _sign_audit(self, data: dict) -> str:
        payload = json.dumps(data, sort_keys=True).encode()
        return hmac.new(self.audit_secret, payload, hashlib.sha256).hexdigest()

    def evaluate(self, trade: ProposedTrade, portfolio: PortfolioState, anomaly_score: float = 0.0) -> Tuple[bool, str]:
        decision_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "symbol": trade.symbol,
            "side": trade.side,
            "size": trade.size,
            "asset_class": trade.asset_class,
            "confidence": trade.confidence,
            "anomaly": anomaly_score,
            "equity": portfolio.equity
        }

        if self.is_kill_switch_active():
            reason = "Kill switch active"
            decision_data["approved"] = False
            decision_data["reason"] = reason
            decision_data["signature"] = self._sign_audit(decision_data)
            # In production: append to immutable log
            return False, reason

        if portfolio.daily_pnl < -portfolio.equity * self.max_daily_loss_pct:
            reason = "Daily loss limit breached"
            decision_data["approved"] = False
            decision_data["reason"] = reason
            decision_data["signature"] = self._sign_audit(decision_data)
            return False, reason

        notional = trade.size * trade.price
        max_notional = portfolio.equity * self.max_position_pct
        if anomaly_score > 0.6:
            max_notional *= 0.3  # reduce on high anomaly
        if notional > max_notional:
            reason = f"Position size exceeds adjusted {self.max_position_pct*100}% of equity (anomaly={anomaly_score:.2f})"
            decision_data["approved"] = False
            decision_data["reason"] = reason
            decision_data["signature"] = self._sign_audit(decision_data)
            return False, reason

        # Asset-class specific (educational)
        if trade.asset_class == "futures" and notional > portfolio.equity * 0.03:
            reason = "Futures position too large (stricter limit)"
            decision_data["approved"] = False
            decision_data["reason"] = reason
            decision_data["signature"] = self._sign_audit(decision_data)
            return False, reason

        if trade.side not in ("buy", "sell"):
            return False, "Invalid side"

        decision_data["approved"] = True
        decision_data["reason"] = "Approved (paper / educational)"
        decision_data["signature"] = self._sign_audit(decision_data)
        # Log signature for disclosure trail
        return True, "Approved (paper / educational)"
