# Momentum rotation bot for QuantConnect.
# Paste this whole file over main.py in a new Python project, then click Backtest.
#
# Once a month: rank the ETFs by their average 3, 6 and 12 month return, hold up to
# 4 that are beating T-bills (25% each), and keep the rest of the money in T-bills.
from AlgorithmImports import *

# ---------------- SETTINGS ----------------
PERIOD = "develop"          # "develop" (mid-2008 to 2020), "holdout" (2021 on) or "full"
STARTING_CASH = 100_000
TOP_N = 4                   # number of equal-sized slots
HOLD_BUFFER = 2             # keep a holding while it ranks in the top TOP_N + HOLD_BUFFER
LOOKBACKS = (63, 126, 252)  # trading days: about 3, 6 and 12 months
SLIPPAGE = 0.0005           # assumed 0.05% worse price on every fill

# One ETF per asset class: stocks, real estate, gold, commodities, Treasuries.
RISK_ASSETS = ["SPY", "IWM", "EFA", "EEM", "VNQ", "GLD", "DBC", "TLT", "IEF"]
CASH = "BIL"                # short-term US Treasury bills
# ------------------------------------------


class MomentumRotation(QCAlgorithm):

    def initialize(self) -> None:
        if PERIOD == "holdout":
            self.set_start_date(2021, 1, 1)
        else:
            self.set_start_date(2008, 6, 1)
        if PERIOD == "develop":
            self.set_end_date(2020, 12, 31)
        self.set_cash(STARTING_CASH)

        self.symbols = {}
        for ticker in RISK_ASSETS + [CASH]:
            security = self.add_equity(ticker, Resolution.HOUR)
            security.set_slippage_model(ConstantSlippageModel(SLIPPAGE))
            self.symbols[ticker] = security.symbol
        self.set_benchmark(self.symbols["SPY"])

        spy = self.symbols["SPY"]
        self.schedule.on(self.date_rules.month_start(spy),
                         self.time_rules.after_market_open(spy, 45),
                         self.rebalance)

    def momentum_scores(self) -> dict:
        """Average return over the lookbacks for every ETF with enough history."""
        needed = max(LOOKBACKS) + 1
        scores = {}
        for ticker, symbol in self.symbols.items():
            bars = self.history(symbol, needed, Resolution.DAILY,
                                data_normalization_mode=DataNormalizationMode.ADJUSTED)
            if len(bars) < needed:
                continue
            close = bars["close"]
            returns = [close.iloc[-1] / close.iloc[-1 - days] - 1 for days in LOOKBACKS]
            scores[ticker] = sum(returns) / len(returns)
        return scores

    def rebalance(self) -> None:
        scores = self.momentum_scores()
        if CASH not in scores:
            self.log("Not enough data; skipping this month.")
            return

        # Only ETFs beating T-bills qualify, strongest first.
        eligible = sorted((t for t in scores if t != CASH and scores[t] > scores[CASH]),
                          key=lambda t: scores[t], reverse=True)

        # Keep current holdings that still rank well, then fill the empty slots.
        picks = [t for t in eligible[:TOP_N + HOLD_BUFFER]
                 if self.portfolio[self.symbols[t]].invested][:TOP_N]
        picks += [t for t in eligible if t not in picks][:TOP_N - len(picks)]

        targets = [PortfolioTarget(self.symbols[t], 1 / TOP_N) for t in picks]
        if len(picks) < TOP_N:
            targets.append(PortfolioTarget(self.symbols[CASH], (TOP_N - len(picks)) / TOP_N))
        self.set_holdings(targets, liquidate_existing_holdings=True)
