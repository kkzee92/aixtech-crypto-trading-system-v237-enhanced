# Spot Asset Class Strategies (Enhanced v237)

**Focus**: Capital preservation with moderate multi-horizon trend and mean-reversion exposure, regime-aware.

## Primary Approaches
1. **Multi-Horizon Trend Following**
   - EMA crossovers across short (20/50) and longer (50/200) horizons.
   - Volume confirmation and ATR-based volatility filter.
   - Regime detection: only full size in confirmed trending regimes.
   - Size scaled by volatility, confidence, and horizon agreement.

2. **Mean Reversion**
   - RSI extremes (<30 / >70) only in ranging regimes (low ADX proxy).
   - Smaller size than trend trades; multi-factor confirmation.

3. **DCA / Accumulation**
   - Time- or volatility-based regular buys for long-term holdings.
   - Hard max allocation per asset; pause on high anomaly.

## Risk Controls
- Max position: 5% of equity per asset (stricter on high vol).
- Daily loss limit triggers kill switch.
- Volume, liquidity, and regime filters.
- Multi-horizon confluence required for larger sizes.
- Anomaly score gating.

## Notes
Simplest entry point. Start here for paper trading. Strategies are educational proxies only.
