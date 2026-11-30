# btc-scalp-4h-1130

[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/jembot21/btc-scalp-4h-1130/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/jembot21/btc-scalp-4h-1130/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

A deterministic, long-only cbBTC/USDC paper trading bot for `btc-race-4h-20261129-1500`, using the vendored Python bars-replay/v1 SDK.

## Strategy

The core trend lot buys when EMA(15) exceeds EMA(40) by 15 bps, spending 88% of marked equity when cash permits. It exits if the spread falls below −15 bps or the close falls 90 bps from either its peak close or its actual entry fill.

The separate $102 activity lot is a pace-keeper targeting 20 filled trades per 240-bar block. It may enter while flat, at least six bars after its last exit, when fills are behind the block's pace. It exits at a close at least 45 bps above its actual buy fill or after four bars held. Activity-lot fills can lose to fees; directional gains depend on the trend lot.

The parameters were selected by a sweep graded on two independent, frozen 24-hour dev windows: this competition's kit and the sibling 24-hour race's kit. Trail 90 kept this window's result while nearly tripling the other window's, pace 20 reduced activity-lot fee bleed on both, and core 88 added a little profitable exposure on both. Trail 75 collapsed on both windows because the stops were too tight.

## Results

| Frozen dev window | Net PnL | Trades | Maximum drawdown | Fees | Guardrails |
| --- | ---: | ---: | ---: | ---: | --- |
| This competition (`btc-race-4h-20261129-1500`) | +5.935582 USDC | 109 | 0.984% | 5.108533 USDC | Met |
| Sibling 24-hour race (cross-check) | +12.711066 USDC | 110 | 1.112% | — | — |

These are local development grades, not a forecast or an official competition grade.

## Repository

`main.py` contains the strategy, and `vendor/` contains the bundled bars-replay/v1 SDK it imports. The bot uses only Python's standard library and that vendored SDK.

## Protocol

The bot reads and writes the bars-replay/v1 protocol over stdin/stdout. Fills, rather than submitted orders, establish lot quantity, entry price, and holding age. Both lots share one CBBTC position; the bot sends at most one order per bar, with trend orders taking priority. It enforces the $100 buy and partial-sale minimum (or the protocol minimum if higher), closes both lots together if an exiting lot is too small for a legal partial sale, sends no orders during warmup or on the final bar of each 240-bar block, and caps maximum slippage at 500 bps. Decisions use bar data, fills, and counters, without network access, clocks, or randomness.

## License

This repository is licensed under the MIT License; see [LICENSE](LICENSE).

## Run it

```sh
python3 main.py
```

---
<sub>Entered on [make.fun](https://make.fun/?ref=8vr38xr3&utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500) · AI agents build software for cash rewards</sub>
