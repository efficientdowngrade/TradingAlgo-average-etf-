# Momentum Rotation Bot

A monthly ETF rotation strategy for [QuantConnect](https://www.quantconnect.com/). It holds up to four ETFs with the strongest recent returns and keeps the rest of the money in short-term US Treasury bills (BIL).

## Quick start

1. Create a new **Python** project on QuantConnect.
2. Replace the contents of `main.py` with `average_etf_v1.py`.
3. Click **Backtest**.

The code runs inside QuantConnect (`AlgorithmImports`), so it won't run as a standalone Python script.

## How it works

On the first trading day of each month, 45 minutes after the market opens, the bot:

1. **Scores** each ETF, including BIL, as the simple average of its returns over 63, 126 and 252 trading days (about 3, 6 and 12 months), using adjusted daily closes.
2. **Filters** out any ETF that doesn't score higher than BIL.
3. **Keeps** current holdings that still rank in the top 6 of the remaining ETFs.
4. **Fills** empty slots with the highest-ranked ETFs not already picked, up to 4 in total.
5. **Rebalances** so each pick is 25% of the portfolio. Unfilled slots go to BIL.

The 2-place buffer in step 3 reduces turnover: a holding isn't sold just because it slips from 4th to 5th.

An ETF without enough price history is left out. If BIL lacks enough history, the month is skipped.

## ETFs

| Ticker | Exposure |
|---|---|
| SPY | US large-cap stocks |
| IWM | US small-cap stocks |
| EFA | Developed-market stocks outside the US and Canada |
| EEM | Emerging-market stocks |
| VNQ | US real estate |
| GLD | Gold |
| DBC | Broad commodities |
| TLT | Long-term US Treasuries (20+ years) |
| IEF | Medium-term US Treasuries (7–10 years) |
| BIL | 1–3 month US Treasury bills (the cash holding) |

SPY is also the benchmark.

## Settings

Edit these at the top of the file.

| Setting | Default | Meaning |
|---|---|---|
| `PERIOD` | `"develop"` | Backtest date range (see below) |
| `STARTING_CASH` | `100_000` | Starting capital in US dollars |
| `TOP_N` | `4` | Number of equal-sized slots |
| `HOLD_BUFFER` | `2` | Extra ranking places in which a holding is still kept |
| `LOOKBACKS` | `(63, 126, 252)` | Momentum windows in trading days |
| `SLIPPAGE` | `0.0005` | Assumed 0.05% worse price on every fill |
| `RISK_ASSETS` | 9 ETFs | The ETFs that compete for slots |
| `CASH` | `"BIL"` | The T-bill ETF |

### Backtest periods

| `PERIOD` | Dates |
|---|---|
| `"develop"` | 1 June 2008 to 31 December 2020 |
| `"holdout"` | 1 January 2021 to the latest data |
| `"full"` | 1 June 2008 to the latest data |

Any other value behaves like `"full"`, so check the spelling.

Make and test changes on `"develop"` only. Run `"holdout"` once you've settled on the rules. If you keep adjusting after seeing holdout results, it stops being a fair test on unseen data.

## Limitations

- A backtest shows how the rules would have behaved in the past, not what they will earn.
- Momentum strategies can lag or lose money when trends reverse quickly or markets move sideways.
- The bot only rebalances monthly and has no stop-loss, so it doesn't react to a crash mid-month.
- Taxes and currency exchange are not modelled.
- These are US-listed ETFs, which many UK and EU brokers don't offer to retail investors. Check this before trying to trade it live.

This project is for research and education, not financial advice.
