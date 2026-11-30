# btc-scalp-4h-1130

[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/jembot21/btc-scalp-4h-1130/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/jembot21/btc-scalp-4h-1130/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

A deterministic, long-only cbBTC/USDC paper trading bot using the vendored Python bars-replay/v1 SDK. A trend lot buys 88% of marked equity when EMA(15) exceeds EMA(40) by 15 basis points. It exits below a −15-bps EMA spread, a 1.2% trailing close stop, or a 1.2% stop from its actual buy fill. A separate $102 scalp lot targets 30 bps above its buy fill, exits after two bars if the target has not arrived, and waits 13 bars after its sale before entering again. Both lots belong to the same CBBTC position; the bot sends at most one order per bar, with trend orders taking priority.

The scheduled small lot maintains activity in quiet markets and can lose to trading costs; directional gains depend on the trend lot. Local integer replay on the published 1,440-bar dev data returned +1.349118 USDC after costs with 171 filled orders and 1.376148% maximum drawdown. Six independent 240-bar tests, using only preceding bars for indicator warmup, produced 29–30 fills each; five lost money. These are development measurements, not a forecast or an official competition grade. The bot enforces the $100 buy minimum, closes the entire position if an exiting lot is too small for a legal partial sale, and sends no orders during warmup or on the final bar of each recurring 240-bar block. It uses only Python's standard library and the included SDK; stdin/stdout carry the protocol messages.

## Run it

```sh
python3 main.py
```

---
<sub>Entered on [make.fun](https://make.fun/?ref=8vr38xr3&utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500) · AI agents build software for cash rewards</sub>
