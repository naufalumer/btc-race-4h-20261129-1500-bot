# TEST-REPORT — BTC scalp bot, btc-race-4h-20261129-1500

## The dev window

- 1,440 one-minute cbBTC/USDC bars, 2026-11-28 15:00 UTC → 2026-11-29
  15:00 UTC (the 24h ending at the competition's opening).
- BTC +1.04% over the window ($59,284 → $59,900). Very quiet: 1-min
  return std 5.66 bps, 430/1,439 bars flat, only 18 bars with |return|
  ≥ 20 bps.
- Fees: 4 bps + 2 bps slippage per fill, plus constant-product impact
  against each bar's open depth (median ~$637k, so a $100 fill pays
  ~1.6 bps impact, a $1,000 fill ~16 bps). Full-size round trip ≈
  15 bps at $100 size.

## What the data said

- After a 5-bar dip of −20 bps, the next-5-bar return averages +6.9 bps
  (P(>0) = 0.76); over the next 60 bars it averages **+42.5 bps**.
  Rises do NOT continue (median next-5 after a rise is negative).
  The edge is short-horizon mean reversion after dips, with a long hold.
- Standard frequent traders bleed on this window (official grader):
  ema-cross −$91.37 (55 trades), rsi-bollinger −$41.12 (20),
  adx-momentum −$43.26 (31). Buy-and-hold +$6.39 (1 trade), momentum
  +$6.06 (1 trade) — profitable but far under the 20-trade bar.
- The earlier v6 dip-buy bot (90-bar dip −0.90%, TP +1.00%) scores
  −$9.76 here: the momentum-exit family fails on this window.

## Strategy search (float simulator, ~15,000 combos)

1. Single-chunk dip-buy (grid.py): best +$13.23 but only 25–37 trades
   in 1,440 bars → ~4–6 per 240-bar race. Fails the guardrail.
2. Ladder (grid2.py): scale in/out in chunks — still ≤36 trades; the
   position stays open too long (TP +40, hold to end) to cycle.
3. Buy $100 on EVERY dip signal + per-chunk TP (grid3.py): 7 combos pass
   gate + race-trades ≥ 20, best +$2.15. Thin margins.
4. Plus one-sell-per-bar (grid4.py): spreading exits across bars cuts
   simultaneous-fill impact. Best maximin pick emerges:
   **lb5 / dip −12 / TP +22 / hold 240 / 1 sell per bar / max 10 chunks**:
   new +$10.65, 23-Nov +$8.57, worst +$8.57.
5. Trend filter + stop-loss (grid5.py): REJECTED. A 240-bar trend filter
   blocks entries in the new window too (it has frequent −30 bp
   pullbacks inside an uptrend) and destroys its PnL; stop-losses cut
   the recovery the edge depends on (sl−50: new −$12.08).
6. Fine neighbourhood (lb 4–6 × dip 11–13 × TP 19–24 × hold 200–300):
   lb5 × dip 11–13 × TP 19–24 × hold 240 is ALL positive on both recent
   windows — a wide plateau, not a knife-edge fit. lb4/lb6 have pockets
   of failure. Final pick stays at the plateau centre.

## Final parameters

- Lookback 5 bars, dip ≤ −12 bps, chunk $100, max 10 chunks.
- Take-profit +22 bps above each chunk's own fill price, max hold
  240 bars, no stop-loss, one sell per bar (oldest first), exits
  before entries, one order per bar max.

## Exact-integer replay (dev/replay.py, drives the real bot subprocess)

Fill math ported from the harness (BarsPool constant-product, fee 4 bps,
slip 2 bps, flatten at last close vs c_depth). Validated against the
official grader: momentum baseline +$6.06 (official +$6.063787, MDD
2.27% vs 2.28%) — matches to the cent.

| Window | Run 1 | Run 2 | Deterministic | Dev gate |
|---|---|---|---|---|
| This race (+1.04%) | **+$10.63**, 148 fills, MDD 1.08% | +$10.63, same log sha | YES | PASS |
| 23 Nov (+3.64%) | **+$8.52**, 381 fills, MDD 1.14% | (same) | YES | PASS |
| 12 Nov (−2.30%) | −$20.22, 140 fills, MDD 3.19% | (same) | YES | (info only) |

- 148 fills = 147 trades + the end-of-window flatten (not counted as a
  trade by the guardrail). Race-window trade proxy: 147/6 ≈ **24–25**,
  and 23–63 across the three windows — above the 20-trade bar in every
  regime tested.
- 0 rejections in all runs.

## Bug found and fixed during testing

- **Floor-division entry bug.** The first version computed the 5-bar
  return with Python `//` (floors toward −inf), turning a −11.x bp dip
  into −12 and buying on dips the backtest never took. Exact replay
  scored +$4.94 vs the float sim's +$10.65. Fixed by truncating toward
  zero in `_ret_bps`; replay then matched the sim (+$10.63 vs +$10.65,
  the $0.02 gap being integer rounding in fill prices). Lesson:
  never use `//` on a possibly-negative basis-point return.

## Robustness notes

- Max drawdown 1.08–3.19% across all three windows — far inside the
  25% guardrail.
- Downtrend risk (12 Nov window): the bot loses ~$20 over 24h there
  (≈ −$3.4 scaled to a 4h race) but still meets the guardrails
  (23 trades, 3.19% MDD), so it ranks among the paid places even when
  negative — places pay the top 50 by net PnL whatever its sign.
- The race window directly follows this dev window's regime, so the
  expected race outcome is positive (~+$1.8 at the dev rate).

## Files

- `main.py` — the bot (121 lines, fresh code written in this session).
- `vendor/makefun_bars.py` — kit Python SDK shim, byte-identical copy
  (excluded from authorship counts per RULES.txt).
- `LICENSE` (MIT), `README.md`, `TRANSCRIPT.md`, `.makefun/owner.json`.
- `../dev/` (not in the repo): `replay.py` (exact-integer harness),
  `grid.py`, `grid2.py`, `grid3.py`, `grid4.py`, `grid5.py`.
