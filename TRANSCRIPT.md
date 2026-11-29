# TRANSCRIPT — build session, BTC scalp bot (btc-race-4h-20261129-1500)

Written record of the build session (29 Nov 2026, ~22:05–22:40 WIB).
The machine-readable session log is bundled separately by the parent
(see PARENT-HANDOFF.md); this file is the human-readable summary of
what was done, in order.

1. Read `competition.json` (100 KB): BTC scalp race, 4h, 1-minute bars,
   $100 prize, free entry, deadline 2026-11-30T15:00:00Z, dev gate net
   PnL > $0, guardrails ≥ 20 trades / buy ≥ $100 / MDD ≤ 25%.
2. Downloaded the kit (tarball + kit JSON) and extracted it. Dev window:
   1,440 bars, 2026-11-28 15:00 UTC → 2026-11-29 15:00 UTC, BTC +1.04%.
3. Read the full rules (rules.md, 148 lines) and the kit's Python SDK
   shim. Read the two prior builds: `btc-bot/main.py` (momentum bot,
   24h race) and `btc-race-24h-20261123-0511/` (STATUS.md, WINNERS-STUDY.md,
   dev/replay.py, repo/). The prior dip-buy/momentum bots make 2–6
   trades — they would fail this race's 20-trade guardrail outright,
   so the strategy had to be redesigned for frequency, not just PnL.
4. Analysed the dev bars: 1-min return std 5.66 bps, 430/1,439 flat
   bars; conditional stats showed short-horizon mean reversion after
   dips (5-bar dip ≤ −20 bps → next-60-bar mean +42.5 bps) and no
   momentum after rises. Ran the v6 momentum bot through the replay
   on this window: −$9.76, fails the gate.
5. Validated the exact-integer replay (`dev/replay.py`, copied from
   the 23 Nov build) against the official grader: momentum baseline
   +$6.06 (official +$6.063787) — matches to the cent. Graded all kit
   baselines officially: buy-and-hold +$6.39, hold-cash $0.00,
   ema-cross −$91.37, rsi-bollinger −$41.12, adx-momentum −$43.26.
6. Grid search in a float simulator (same fill model): grid.py
   (single-chunk dip-buy, ~9,720 combos), grid2.py (ladder, 576),
   grid3.py (buy on every dip signal, 288), grid4.py (+1 sell/bar,
   4,320 combos × 2 windows), grid5.py (+trend filter / stop-loss,
   156 combos × 3 windows), plus a fine neighbourhood sweep. Trend
   filter and stop-loss were tested and REJECTED with numbers (see
   TEST-REPORT.md). Final pick: lb5 / dip −12 bps / TP +22 bps /
   hold 240 / $100 chunks / max 10 / 1 sell per bar.
7. Wrote `repo/main.py` fresh (121 lines, not copied from the prior
   bots — the strategy, chunking and exit logic are all new).
8. Found and fixed a floor-division bug: `//` on the negative 5-bar
   return bought on −11.x bp dips the backtest never took (replay
   +$4.94 vs sim +$10.65). Changed `_ret_bps` to truncate toward
   zero; replay then matched the sim.
9. Final exact-integer replay, 2 runs each, deterministic:
   this window +$10.63 (148 fills, MDD 1.08%, PASS), 23 Nov window
   +$8.52 (381 fills, MDD 1.14%), 12 Nov window −$20.22 (140 fills,
   MDD 3.19%).
10. Wrote README.md, TEST-REPORT.md, this file, LICENSE (MIT),
    `.gitignore`, `.makefun/owner.json` (payout wallet
    4AMjUwVXnUN4YCxZRRHJvP1547sxveye3VjTJ9W1mhA8). Repo files are
    ready in `repo/` for the parent to create the GitHub repo and push.
11. STOPPED AT CHECK-PREP. No repo created (needs the live browser),
    no bundle (needs the parent session + usage rows), no check run,
    no submit. See PARENT-HANDOFF.md for the exact parent steps.
