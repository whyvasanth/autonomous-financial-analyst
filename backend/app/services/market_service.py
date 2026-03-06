from __future__ import annotations

import hashlib
from datetime import datetime

import numpy as np
import pandas as pd
import yfinance as yf


class MarketService:
    def fetch_price_history(self, ticker: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
        data = yf.download(ticker, period=period, interval=interval, auto_adjust=False, progress=False, threads=False)
        if data is None or data.empty:
            return self._mock_price_history(ticker)
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [col[0] for col in data.columns]
        return data

    def _mock_price_history(self, ticker: str, days: int = 252) -> pd.DataFrame:
        seed = int(hashlib.md5(ticker.upper().encode("utf-8")).hexdigest(), 16) % (2**32)
        rng = np.random.default_rng(seed)

        end = datetime.utcnow().date()
        dates = pd.bdate_range(end=end, periods=days)

        base_price = 80 + (seed % 220)
        daily_rets = rng.normal(loc=0.0004, scale=0.02, size=days)

        prices = [float(base_price)]
        for r in daily_rets[1:]:
            prices.append(max(1.0, prices[-1] * (1 + float(r))))

        close = np.array(prices)
        open_price = close * (1 + rng.normal(0, 0.002, size=days))
        high = np.maximum(open_price, close) * (1 + rng.uniform(0.0, 0.01, size=days))
        low = np.minimum(open_price, close) * (1 - rng.uniform(0.0, 0.01, size=days))
        volume = rng.integers(2_000_000, 12_000_000, size=days)

        return pd.DataFrame(
            {
                "Open": open_price,
                "High": high,
                "Low": low,
                "Close": close,
                "Adj Close": close,
                "Volume": volume,
            },
            index=dates,
        )
