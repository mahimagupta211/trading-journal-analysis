"""Trading journal analysis: P&L, win rate, profit factor, expectancy, drawdown."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

STARTING_CAPITAL = 25_000  # change to your account size

df = pd.read_csv("data/trades.csv", parse_dates=["trade_date"]).sort_values(["trade_date", "trade_id"])
df["cum_pnl"] = df["net_pnl"].cumsum()
df["equity"] = STARTING_CAPITAL + df["cum_pnl"]
df["peak"] = df["equity"].cummax()
df["drawdown"] = df["equity"] - df["peak"]
df["drawdown_pct"] = df["drawdown"] / df["peak"] * 100

wins, losses = df[df.net_pnl > 0], df[df.net_pnl <= 0]
win_rate = len(wins) / len(df)
avg_win, avg_loss = wins.net_pnl.mean(), losses.net_pnl.mean()
profit_factor = wins.net_pnl.sum() / abs(losses.net_pnl.sum())
expectancy = win_rate * avg_win + (1 - win_rate) * avg_loss

daily = df.groupby("trade_date")["net_pnl"].sum()
sharpe = (daily.mean() / daily.std()) * (252 ** 0.5) if daily.std() else float("nan")

print("=== OVERALL ===")
print(f"Trades:            {len(df)}")
print(f"Net P&L:           ${df.net_pnl.sum():,.2f}")
print(f"Win rate:          {win_rate:.1%}")
print(f"Avg win / loss:    ${avg_win:,.2f} / ${avg_loss:,.2f}")
print(f"Profit factor:     {profit_factor:.2f}")
print(f"Expectancy/trade:  ${expectancy:,.2f}")
print(f"Max drawdown:      ${df.drawdown.min():,.2f} ({df.drawdown_pct.min():.1f}%)")
print(f"Sharpe (daily):    {sharpe:.2f}")

def breakdown(col):
    g = df.groupby(col).agg(trades=("trade_id", "count"), net_pnl=("net_pnl", "sum"),
                            win_rate=("net_pnl", lambda s: (s > 0).mean()))
    return g.sort_values("net_pnl", ascending=False).round(2)

for col in ["symbol", "strategy", "instrument_type", "side"]:
    print(f"\n=== BY {col.upper()} ===\n{breakdown(col)}")

df["weekday"] = df.trade_date.dt.day_name()
print(f"\n=== BY WEEKDAY ===\n{breakdown('weekday')}")

fig, ax = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
ax[0].plot(df.trade_date, df.equity); ax[0].set_title("Equity curve"); ax[0].grid(alpha=.3)
ax[1].fill_between(df.trade_date, df.drawdown_pct, 0, color="red", alpha=.4)
ax[1].set_title("Drawdown %"); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("output/equity_drawdown.png", dpi=120)

breakdown("strategy").net_pnl.plot(kind="bar", title="Net P&L by strategy", figsize=(7, 4))
plt.tight_layout(); plt.savefig("output/pnl_by_strategy.png", dpi=120)
print("\nCharts saved to output/")
