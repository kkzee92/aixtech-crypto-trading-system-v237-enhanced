# Perpetual Futures Strategies (Enhanced v237)

**Focus**: Funding-aware momentum and basis trades with strict capital preservation.

## Approaches
- Funding rate threshold filters for directional bias.
- Multi-horizon momentum with leverage caps (educational max 2-3x notional).
- Basis/spread monitoring.
- Volatility regime adaptation: reduce size in high ATR.
- Mandatory tighter RiskGate limits.

## Risk
- Max notional 3% equity.
- Kill switch on funding extremes or high anomaly.
