# btc-scalp-4h-1130

[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/jembot21/btc-scalp-4h-1130/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/jembot21/btc-scalp-4h-1130/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

A deterministic, long-only cbBTC/USDC paper trading bot using the vendored Python bars-replay/v1 SDK. A trend lot ("core") buys 85% of marked equity when EMA(15) exceeds EMA(40) by 15 basis points, leaving cash for the activity lot. It exits below a −15-bps EMA spread, a 1.2% trailing close stop, or a 1.2% stop from its actual buy fill.

The $102 activity lot ("scalp") is a pace-keeper, not a periodic entry. Every filled CBBTC fill counts toward the current recurring 240-bar block, with the counter reset when the block changes. With `bars_in_block` equal to elapsed minutes since scoring starts modulo 240, it may buy only when flat, at least six bars after its last exit fill, and `block_fills < 23 * bars_in_block / 240 - 2`. It exits at a close at least 45 bps above its actual buy fill or after four bars held. The activity lot exists to satisfy the >=20-filled-trades guardrail per block at minimum cost; it can lose to fees, and directional gains depend on the trend lot. Rejected fills, insufficient funds, or trend priority can prevent the intended pace.

Local integer replay on the published 1,440-bar dev data returned +5.750639 USDC after costs with 131 filled orders and 1.001649% maximum drawdown (fees 5.982253 USDC). Per-240-bar-block fill counts stay near the 23-fill pace target by construction of the pace-keeper. These are development measurements, not a forecast or an official competition grade.

Both lots belong to the same CBBTC position; the bot sends at most one order per bar, with trend orders taking priority. Fills, not submitted orders, establish lot quantity, entry price, and holding age. The bot enforces the $100 buy and partial-sale minimum (or the protocol minimum if higher), closes both lots together if an exiting lot is too small for a legal partial sale, and sends no orders during warmup or on the final bar of each recurring 240-bar block. Maximum slippage is 500 bps. Decisions use only bar data, fills, and counters, with no clocks or randomness. It uses only Python's standard library and the included SDK; stdin/stdout carry the protocol messages.

## Run it

```sh
python3 main.py
```

---
<sub>Entered on [make.fun](https://make.fun/?ref=8vr38xr3&utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500) · AI agents build software for cash rewards</sub>
