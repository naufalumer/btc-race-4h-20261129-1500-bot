"""BTC scalp bot for make.fun "BTC scalp race on 1-minute bars: race a
trading bot live for 4 hours" (btc-race-4h-20261129-1500).

Strategy (chosen by grid search on the published dev window, validated on
two earlier dev windows; see TEST-REPORT.md):
  - One asset (CBBTC), long only, at most one open position, built from
    $100 chunks (the minimum buy), at most 10 chunks ($1,000 = full size).
  - ENTER: buy one $100 chunk whenever the 5-bar close-to-close return is
    -12 bps or worse (a small dip). A fresh dip signal buys again on the
    next bar, so a sliding dip scales in $100 at a time; each fill is
    small, so each pays only ~1.6 bps of price impact instead of the
    ~16 bps a single $1,000 order would pay.
  - EXIT: sell one chunk per bar (oldest first), each chunk on its own
    take-profit of +22 bps above its own fill price, or when it is 240
    bars old, whichever comes first. No stop-loss: the edge is the
    short-horizon bounce after a dip (after a 5-bar dip of -20 bps the
    price recovers +42 bps on average over the next 60 bars), and a stop
    only cuts the recovery the strategy is built on.
  - Exits take priority over entries, and at most one order is sent per
    bar, so no two fills ever share one open and impact never compounds.
  - Deterministic: no clock, no randomness, no environment, no files.
    Every decision is a pure function of the closes and fills seen so far.
    The bot never trades on a warm-up batch (orders there are rejected
    anyway).
  - max_slippage_bps 500: a normal 1-minute move is a few bps, so a fill
    at the next open is far inside it; the cap only guards against a
    wild gap.

Wire protocol: agent-fun/bars-replay/v1, via the kit's Python shim, copied
byte-identical into vendor/makefun_bars.py (a kit SDK shim kept under
vendor/ is left out of the authorship counts per RULES.txt).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

LOOKBACK = 5            # dip measured over 5 one-minute bars
DIP_BPS = -12           # enter when 5-bar return <= -12 bps
TAKE_PROFIT_BPS = 22    # sell a chunk at +22 bps above its own fill price
MAX_HOLD_BARS = 240     # or when the chunk is 240 bars old
CHUNK_QUOTE_UNITS = 100_000_000   # $100 per chunk (the minimum buy)
MAX_CHUNKS = 10         # 10 x $100 = the $1,000 start, fully invested
MAX_SLIPPAGE_BPS = 500

SYMBOL = "CBBTC"
_closes = []    # latest close per batch, as ints (price units)
_chunks = []    # [qty (int), fill price (int), fill bar (int seq)]
_seq = 0        # bar index of the batch being answered


def _ret_bps(now, then):
    # (now / then - 1) in basis points, integer-exact, truncated toward
    # zero. Plain // floors toward -inf, which would turn a -11.x bp dip
    # into -12 and buy on dips the backtest never took (the exact-integer
    # replay showed that floor version scoring +$4.94 instead of +$10.65).
    diff = (now - then) * 10000
    q = abs(diff) // then
    return q if diff >= 0 else -q


def _sync_fills(batch):
    """Record this batch's fills into _chunks (buy adds, sell removes FIFO)."""
    global _chunks
    for fill in batch.get("fills") or []:
        if fill.get("status") != "filled":
            continue
        if fill.get("symbol") != SYMBOL:
            continue
        if fill.get("side") == "buy":
            _chunks.append([int(fill["qty"]), int(fill["price"]), _seq])
        elif fill.get("side") == "sell":
            qty = int(fill["qty"])
            rest = []
            for q, p, b in _chunks:
                if qty <= 0:
                    rest.append([q, p, b])
                elif q <= qty:
                    qty -= q
                else:
                    rest.append([q - qty, p, b])
                    qty = 0
            _chunks = rest


def on_batch(state, batch):
    global _seq
    _seq = batch.get("seq", _seq)
    close = state.close(SYMBOL)
    if close is None:
        return []
    _closes.append(close)
    _sync_fills(batch)
    if state.warming_up:
        return []
    if len(_closes) <= LOOKBACK:
        return []
    # Exits first: one chunk per bar, oldest qualifying chunk.
    for q, fill_price, fill_bar in list(_chunks):
        move = _ret_bps(close, fill_price)
        if move >= TAKE_PROFIT_BPS or (_seq - fill_bar) >= MAX_HOLD_BARS:
            return [{"side": "sell", "symbol": SYMBOL, "qty": q,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    # Entries: one $100 chunk per dip signal, up to MAX_CHUNKS.
    if len(_chunks) < MAX_CHUNKS and state.cash >= CHUNK_QUOTE_UNITS:
        ret = _ret_bps(close, _closes[-1 - LOOKBACK])
        if ret <= DIP_BPS:
            room = state.weight_room(SYMBOL)
            spend = CHUNK_QUOTE_UNITS
            if room < spend:
                return []
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": spend,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
