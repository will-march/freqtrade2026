# freqtrade2026

Time-series momentum strategy for BTC/ETH perpetual futures (Binance USDT-M),
built on [freqtrade](https://www.freqtrade.io). Currently **paper trading**
(dry-run) — see [DEPLOY.md](DEPLOY.md) for running it on a free VPS.

## Strategy: TSMomentumFutures

Daily-timeframe momentum with a majority vote of the 30/60/90-day return signs:

- **Long, 2x leverage** when at least 2 of 3 lookbacks are positive
- **Short, 1x leverage** only when all 3 are negative *and* price < 100-day EMA
- Exit when the vote weakens; wide disaster stop only (no tight trailing stops)

Backtest 2022-05 → 2026-07 (fees + funding included): +403%, CAGR 47%,
max drawdown 20%, every calendar year profitable.

**Caveat:** the signal was selected on the same window it was backtested on,
so forward performance is expected to be worse. That's what the paper-trading
phase is for. Nothing here is financial advice; leveraged crypto futures can
lose money quickly.

## Local usage

```bash
uv venv --python 3.12 .venv
VIRTUAL_ENV=$PWD/.venv uv pip install freqtrade scipy
.venv/bin/freqtrade download-data --config config.json --timerange 20220101- -t 1h 4h 1d
.venv/bin/freqtrade backtesting --config config.json --strategy TSMomentumFutures --timerange 20220301-
```
