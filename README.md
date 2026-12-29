# ETF Momentum Rotation Bot

A monthly momentum rotation strategy written in Python for [QuantConnect](https://www.quantconnect.com/).

Once a month it ranks a set of ETFs by momentum, holds up to four that are beating US Treasury bills, and keeps the rest of the money in T-bills.

## Strategy

On the first trading day of each month, 45 minutes after the market opens:

1. **Score** each ETF by the average of its 3, 6 and 12 month returns (63, 126 and 252 trading days), using adjusted daily prices.
2. **Filter** to the ETFs that score higher than BIL (T-bills).
3. **Keep** current holdings that still rank in the top 6, up to 4 of them.
4. **Fill** any empty slots with the highest-ranked ETFs not already picked.
5. **Rebalance** to 25% per slot. Unfilled slots go to BIL.

The top-6 buffer reduces turnover: a holding isn't sold just because it slips to fifth or sixth place.

## ETFs

| Ticker | Exposure |
|--------|----------|
| SPY | US large-cap stocks |
| IWM | US small-cap stocks |
| EFA | Developed-market stocks outside the US and Canada |
| EEM | Emerging-market stocks |
| VNQ | US real estate |
| GLD | Gold |
| DBC | Commodities |
| TLT | Long-term US Treasuries |
| IEF | Intermediate-term US Treasuries |
| BIL | Short-term US Treasury bills (cash position) |

## Running a backtest

1. Create a new Python project on QuantConnect.
2. Replace the contents of `main.py` with the contents of `average_etf_v2.py`.
3. Click **Backtest**.

## Settings

Edit these at the top of the file.

| Setting | Default | Description |
|---------|---------|-------------|
| `PERIOD` | `"develop"` | Date range to test (see below) |
| `STARTING_CASH` | `100_000` | Starting portfolio value in USD |
| `TOP_N` | `4` | Number of equal-sized slots |
| `HOLD_BUFFER` | `2` | Extra ranks a holding can slip before it is replaced |
| `LOOKBACKS` | `(63, 126, 252)` | Momentum windows in trading days |
| `SLIPPAGE` | `0.0005` | Assumed 0.05% worse price on every fill |
| `RISK_ASSETS` | 9 ETFs | ETFs eligible for ranking |
| `CASH` | `"BIL"` | Where unused money is held |

### Test periods

| `PERIOD` | Dates | Purpose |
|----------|-------|---------|
| `"develop"` | June 2008 to December 2020 | Building and tuning the strategy |
| `"holdout"` | January 2021 onward | Checking it on data not used for tuning |
| `"full"` | June 2008 onward | The whole history |

To keep the holdout test meaningful, avoid changing the strategy based on its results.

The benchmark is SPY.

## Limitations

- Momentum strategies can lag badly in choppy markets and when trends reverse suddenly.
- Signals update only once a month, so the bot can't react to a crash in the middle of a month.
- Backtests don't capture everything about live trading, such as taxes and actual fill prices.

## Disclaimer

This project is for education and research only. It is not financial advice. Past performance does not guarantee future results, and you use this code at your own risk.
