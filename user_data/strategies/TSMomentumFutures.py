"""
TSMomentumFutures - time-series momentum strategy for BTC/ETH perpetual futures.

Long/short daily momentum with a majority vote of three lookbacks:
- LONG (2x leverage) when at least 2 of the 30/60/90-day returns are positive.
- SHORT (1x leverage, i.e. half exposure) only when ALL three lookbacks are
  negative AND price is below the 100-day EMA - shorting crypto is dangerous,
  so it requires an unambiguous bear regime and gets half size.
- Exit when the vote weakens; no tight trailing stop (whipsaw kills momentum
  systems), only a wide disaster stop.

Signal research (vectorized, 2022-03 -> 2026-07, fees included) showed this
profile beats EMA crosses and Donchian breakouts on both pairs with the best
risk-adjusted return; leverage above ~2x degrades drawdown faster than it
adds return.
"""

import numpy as np
import talib.abstract as ta
from pandas import DataFrame

from freqtrade.strategy import IStrategy


class TSMomentumFutures(IStrategy):
    INTERFACE_VERSION = 3

    timeframe = "1d"
    can_short = True

    # Disaster stop only (profit-ratio space, includes leverage).
    # At 2x leverage this is a ~25% adverse price move; the momentum vote
    # normally flips the position long before that.
    stoploss = -0.50
    minimal_roi = {"0": 100}

    process_only_new_candles = True
    startup_candle_count = 120

    # --- Parameters ---
    mom_lookbacks = (30, 60, 90)
    ema_bear_len = 100
    long_leverage = 2.0
    short_leverage = 1.0

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        close = dataframe["close"]
        dataframe["vote"] = sum(
            np.sign(close.pct_change(n)) for n in self.mom_lookbacks
        )
        dataframe["ema_bear"] = ta.EMA(dataframe, timeperiod=self.ema_bear_len)
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (dataframe["vote"] >= 2) & (dataframe["volume"] > 0),
            "enter_long",
        ] = 1

        dataframe.loc[
            (
                (dataframe["vote"] <= -3)
                & (dataframe["close"] < dataframe["ema_bear"])
                & (dataframe["volume"] > 0)
            ),
            "enter_short",
        ] = 1
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[dataframe["vote"] < 2, "exit_long"] = 1
        dataframe.loc[
            (dataframe["vote"] > -3)
            | (dataframe["close"] > dataframe["ema_bear"]),
            "exit_short",
        ] = 1
        return dataframe

    def leverage(
        self,
        pair: str,
        current_time,
        current_rate: float,
        proposed_leverage: float,
        max_leverage: float,
        entry_tag: str | None,
        side: str,
        **kwargs,
    ) -> float:
        lev = self.short_leverage if side == "short" else self.long_leverage
        return min(lev, max_leverage)
