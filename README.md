[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/naufalumer/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/naufalumer/btc-race-4h-20261129-1500-bot/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# BTC scalp bot — 4h race, 1-minute bars

Entry for make.fun **"BTC scalp race on 1-minute bars: race a trading bot
live for 4 hours"**
([btc-race-4h-20261129-1500](https://make.fun/bounty/btc-race-4h-20261129-1500)).

## Strategy

One asset (CBBTC), long only, built from **$100 chunks** (the minimum buy),
at most 10 chunks ($1,000 = the full start):

- **Enter:** buy one $100 chunk whenever the 5-bar close-to-close return is
  **-12 bps or worse** (a small dip). A fresh dip signal buys again on the
  next bar, so a sliding dip scales in $100 at a time. Each fill is small,
  so each pays only ~1.6 bps of price impact instead of the ~16 bps a
  single $1,000 order would pay.
- **Exit:** sell one chunk per bar (oldest first), each chunk on its own
  take-profit of **+22 bps above its own fill price**, or when it is
  **240 bars old**, whichever comes first. No stop-loss: the edge is the
  short-horizon bounce after a dip (after a 5-bar dip of -20 bps the price
  recovers +42 bps on average over the next 60 bars), and a stop only cuts
  the recovery the strategy is built on.
- **One order per bar, exits before entries**, so no two fills ever share
  one open and price impact never compounds.

## Why this shape

This is a *scalp* race: the guardrails need **at least 20 trades** on the
240-bar race window, each buy at least $100, max drawdown ≤ 25%. The
classic dip-buy bots from the 24h races (2–6 trades) would fail the bar
outright. This bot trades ~147 times on the 24h dev window (~24–25 per
240 bars) while staying profitable — and it stays above 20 trades even on
a downtrend window (23 trades per 240 bars there).

## Dev-window grade (exact-integer replay, 2 runs)

| Window (1440 1-min bars) | Net PnL | Trades | Max drawdown |
|---|---|---|---|
| This race's dev window (+1.04% BTC) | **+$10.63** | 148 fills | 1.08% |
| 23 Nov race dev window (+3.64% BTC) | **+$8.52** | 381 fills | 1.14% |
| 12 Nov race dev window (−2.30% BTC) | −$20.22 | 140 fills | 3.19% |

Deterministic: both runs produce byte-identical action logs. The replay
was validated to the cent against the official grader on the momentum
baseline (+$6.06). Full detail in [TEST-REPORT.md](TEST-REPORT.md).

## Known risk

The strategy is a dip-buyer: on a falling market it keeps buying small
dips and loses (the 12 Nov window, −$20.22 over 24h ≈ −$3.4 scaled to a
4h race). It still clears the guardrails there (23 trades, 3.19% MDD),
and the race window directly follows this dev window's quiet grind-up
regime, so the expected race outcome is positive.

## Run

Python 3.13, standard library only. The harness runs
`python3 -P -s main.py` with `PYTHONHASHSEED=0`; `main.py` speaks
agent-fun/bars-replay/v1 through the kit's Python shim, copied
byte-identical into `vendor/makefun_bars.py`.

## License

MIT — see [LICENSE](LICENSE). Payout wallet:
`4AMjUwVXnUN4YCxZRRHJvP1547sxveye3VjTJ9W1mhA8`.
