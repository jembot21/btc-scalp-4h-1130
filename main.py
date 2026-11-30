"""Long-only cbBTC trend-and-scalp bot for agent-fun/bars-replay/v1.

A trend lot enters when EMA(15) exceeds EMA(40) by 15 basis points,
spending 88% of marked equity when cash permits. It exits when that spread
falls below -15 bps or the close falls 120 bps from its peak close or
actual entry fill.
A separate $102 scalp lot seeks a 30-bps gain over its actual buy fill,
or exits after two bars, then waits 13 bars from its sell fill to re-enter.
The two lots share one CBBTC position; orders are serialized and trend
orders take priority. Small scalp sizing limits the cost of maintaining
activity during quiet periods; the trend lot supplies directional upside.

Fills, not submitted orders, establish quantity, entry price and holding
age. History updates through warmup, but orders wait until scoring starts.
Every buy meets the $100 minimum and every partial sale is checked against
that minimum at the latest close. If an exiting lot is too small for a
partial sale, both lots are closed together instead of trapping inventory.
Each recurring four-hour block's last close is observation-only, including
the race's final (240th) bar.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
from makefun_bars import BPS, run

SYMBOL = "CBBTC"
FAST = 15
SLOW = 40
TREND_BPS = 15
TRAIL_BPS = 120
CORE_SIZE_BPS = 8800
SCALP_USDC = 102
SCALP_TARGET_BPS = 30
SCALP_HOLD = 2
SCALP_COOLDOWN = 13
MAX_SLIPPAGE_BPS = 500
BLOCK_BARS = 240


class Strategy:
    def __init__(self):
        self.fast = None
        self.slow = None
        self.qty = {"core": 0, "scalp": 0}
        self.entry_price = {"core": 0, "scalp": 0}
        self.entry_seq = {"core": 0, "scalp": 0}
        self.peak = 0
        self.last_scalp_exit = -10**9

    def on_batch(self, state, batch):
        for fill in batch["fills"]:
            if fill["symbol"] != SYMBOL or fill["status"] != "filled":
                continue
            lot = fill["client_id"].split("-", 1)[0]
            if lot == "all" and fill["side"] == "sell":
                self.qty = {"core": 0, "scalp": 0}
                self.last_scalp_exit = state.seq
                continue
            if lot not in self.qty:
                continue
            if fill["side"] == "buy":
                self.qty[lot] += int(fill["qty"])
                self.entry_price[lot] = int(fill["price"])
                self.entry_seq[lot] = state.seq
                if lot == "core":
                    self.peak = 0
            else:
                self.qty[lot] = max(0, self.qty[lot] - int(fill["qty"]))
                if lot == "scalp":
                    self.last_scalp_exit = state.seq

        bar = next((b for b in batch["bars"] if b["symbol"] == SYMBOL), None)
        if bar is None:
            return []
        close = int(bar["c"])
        if self.fast is None:
            self.fast = self.slow = float(close)
        else:
            self.fast = close * (2 / (FAST + 1)) + self.fast * (1 - 2 / (FAST + 1))
            self.slow = close * (2 / (SLOW + 1)) + self.slow * (1 - 2 / (SLOW + 1))
        self.peak = max(self.peak, close) if self.qty["core"] else close

        elapsed_ms = state.t - state.hello["first_close_ms"] - state.warmup_bars * 60_000
        block = max(0, elapsed_ms // (BLOCK_BARS * 60_000))
        last_close_ms = state.hello["first_close_ms"] + (
            state.warmup_bars + block * BLOCK_BARS + 239
        ) * 60_000
        if state.warming_up or state.t >= last_close_ms:
            return []

        spread = (self.fast / self.slow - 1) * BPS
        if self.qty["core"] and (
            spread < -TREND_BPS
            or close * BPS <= self.peak * (BPS - TRAIL_BPS)
            or close * BPS <= self.entry_price["core"] * (BPS - TRAIL_BPS)
        ):
            return self.sell(state, "core")
        desired = state.equity * CORE_SIZE_BPS // BPS
        if not self.qty["core"] and spread > TREND_BPS and state.cash >= desired:
            return self.buy(state, "core", desired)
        if self.qty["scalp"]:
            held = state.seq - self.entry_seq["scalp"]
            target = close * BPS >= self.entry_price["scalp"] * (BPS + SCALP_TARGET_BPS)
            if held >= SCALP_HOLD or target:
                return self.sell(state, "scalp")
        elif state.seq - self.last_scalp_exit >= SCALP_COOLDOWN:
            return self.buy(state, "scalp", SCALP_USDC * 10 ** state.hello["capital"]["quote_scale"])
        return []

    def buy(self, state, lot, requested):
        minimum = max(100 * 10 ** state.hello["capital"]["quote_scale"],
                      int(state.hello["fees"]["min_notional_quote_units"]))
        amount = min(max(minimum, requested), state.cash, state.weight_room(SYMBOL))
        if amount < minimum:
            return []
        return [{"side": "buy", "symbol": SYMBOL,
                 "client_id": f"{lot}-buy-{state.seq}",
                 "notional_quote_units": amount,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]

    def sell(self, state, lot):
        position = state.positions.get(SYMBOL)
        if position is None or not position.qty:
            return []
        quantity = min(self.qty[lot], position.qty)
        minimum = int(state.hello["fees"]["min_notional_quote_units"])
        if not quantity:
            return []
        if quantity < position.qty and state.value(SYMBOL, quantity) < minimum:
            quantity = position.qty
            lot = "all"
        return [{"side": "sell", "symbol": SYMBOL,
                 "client_id": f"{lot}-sell-{state.seq}", "qty": quantity,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]


if __name__ == "__main__":
    run(Strategy().on_batch)
