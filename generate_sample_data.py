"""Generates SAMPLE (synthetic) trades. Replace data/trades.csv with your real broker export."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
n = 300
instruments = {"ES": ("Futures", 50), "NQ": ("Futures", 20), "SPY": ("Options", 100),
               "QQQ": ("Options", 100), "AAPL": ("Options", 100), "TSLA": ("Options", 100)}
strategies = ["Breakout", "Reversal", "Trend Follow", "Scalp"]
dates = pd.bdate_range("2025-01-02", periods=180)

rows = []
for i in range(n):
    sym = rng.choice(list(instruments))
    kind, mult = instruments[sym]
    strat = rng.choice(strategies)
    d = rng.choice(dates)
    qty = int(rng.integers(1, 6))
    win = rng.random() < 0.46                      # ~46% win rate
    pnl = rng.normal(380, 150) if win else -rng.normal(240, 90)
    pnl = round(float(pnl) * qty / 2, 2)
    fees = round(2.5 * qty, 2)
    rows.append([f"T{i+1:04d}", pd.Timestamp(d).date(), sym, kind, strat,
                 rng.choice(["Long", "Short"]), qty, round(pnl - fees, 2), fees])

df = pd.DataFrame(rows, columns=["trade_id", "trade_date", "symbol", "instrument_type",
                                 "strategy", "side", "quantity", "net_pnl", "fees"])
df = df.sort_values(["trade_date", "trade_id"])
df.to_csv("data/trades.csv", index=False)
print(f"Wrote {len(df)} sample trades")
