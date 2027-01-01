# ccxt-tiktape

Full Hyperliquid OHLCV history in [CCXT](https://github.com/ccxt/ccxt), past the
5000-candle limit.

`ccxt.hyperliquid().fetch_ohlcv()` only reaches the most recent 5000 candles per
interval: about 3.5 days of 1m bars. `ccxt-tiktape` is a drop-in subclass of
`ccxt.hyperliquid` whose `fetch_ohlcv()` is served by the
[TikTape](https://tiktape.xyz/?utm_source=pypi&utm_medium=readme&utm_campaign=ccxt-tiktape)
archive instead, with the same symbols, timeframes and return format. Everything
else (markets, tickers, funding rate history, order books) still comes from
Hyperliquid's public API through CCXT.

**Get an API key with full history, 14 days free (then USD 19/month, card required, cancel anytime):
[tiktape.xyz/start](https://tiktape.xyz/start?plan=monthly&utm_source=pypi&utm_medium=readme&utm_campaign=ccxt-tiktape).**
For a single backfill, one-time [Candle Packs](https://tiktape.xyz/pricing?utm_source=pypi&utm_medium=readme&utm_campaign=ccxt-tiktape#candlePackCard)
are USD 7, 12 or 17 (500k, 2M or 10M candles, valid 12 months, OHLCV only).
To look at the data first, see the [free sample dataset](#free-sample-dataset) or try **Keyless Preview Mode** (no API key needed): `GET https://tiktape.xyz/api/v1/coverage`, `GET https://tiktape.xyz/api/v1/metadata`, or any dataset (`ohlcv`, `funding`, `oi`, `liquidations`, `wallets`) & `/mcp` for the frozen 72h window (`2025-12-29..2025-12-31`, `BTC/ETH/SOL/HYPE/ARB/DOGE` + top-20 wallets).

## Install

```bash
pip install ccxt-tiktape
```

## Quick start

```python
import os
import ccxt_tiktape

exchange = ccxt_tiktape.tiktape({"apiKey": os.environ["TIKTAPE_API_KEY"]})

# 1m candles from 7 days ago: older than the 5000 bars ccxt.hyperliquid can reach.
since = exchange.milliseconds() - 7 * 24 * 60 * 60 * 1000
candles = exchange.fetch_ohlcv(
    "BTC/USDC:USDC", "1m", since=since, limit=10_000, params={"paginate": True}
)

print(len(candles), "candles from", exchange.iso8601(candles[0][0]))
# 10000 candles from 2026-11-16T05:12:00.000Z
```

Rows are standard CCXT candles: `[open_time_ms, open, high, low, close, volume]`,
ascending, floats.

### Runnable examples

Each script runs as is with `TIKTAPE_API_KEY` set ([get a key](https://tiktape.xyz/start?plan=monthly&utm_source=github&utm_medium=readme&utm_campaign=ccxt-tiktape-examples), 14 days free):

| Script | What it shows |
|---|---|
| [`past_5000_limit.py`](https://github.com/tiktape/ccxt-tiktape/blob/main/examples/past_5000_limit.py) | 7 days of BTC 1m: `ccxt.hyperliquid` stops at 5000 candles, `ccxt-tiktape` returns all ~10,000 |
| [`download_csv.py`](https://github.com/tiktape/ccxt-tiktape/blob/main/examples/download_csv.py) | Any symbol, timeframe and day range to CSV |
| [`sma_crossover_backtest.py`](https://github.com/tiktape/ccxt-tiktape/blob/main/examples/sma_crossover_backtest.py) | A stdlib-only SMA crossover backtest on ETH 1h |

```bash
git clone https://github.com/tiktape/ccxt-tiktape && cd ccxt-tiktape/examples
pip install ccxt-tiktape
TIKTAPE_API_KEY=tt_... python past_5000_limit.py
# ccxt.hyperliquid    5000 candles, first 2026-11-20T23:21:00.000Z
# ccxt-tiktape       10078 candles, first 2026-11-17T10:41:00.000Z
```

### Swap it into existing code

```python
import ccxt
import ccxt_tiktape  # registers ccxt.tiktape

exchange = ccxt.tiktape({"apiKey": "tt_..."})   # was: ccxt.hyperliquid()
exchange.load_markets()                          # Hyperliquid markets, unchanged
exchange.fetch_ohlcv("ETH/USDC:USDC", "1h", since=..., limit=1000)
exchange.fetch_funding_rate_history("ETH/USDC:USDC", since=...)  # Hyperliquid API
```

### Parameters

| Argument | Meaning |
|---|---|
| `symbol` | Any Hyperliquid perp (`BTC/USDC:USDC`) or spot market CCXT knows |
| `timeframe` | `1m 3m 5m 15m 30m 1h 2h 4h 6h 8h 12h 1d 3d 1w 1M` |
| `since` | Earliest candle open time, ms |
| `limit` | Number of candles (default 500; up to 10000 per request) |
| `params["until"]` | Latest candle open time, exclusive, ms |
| `params["paginate"]` | `True` to follow pages from `since` until `until`/now or `limit` |

Requests are spaced 1 s apart by default (TikTape allows 60 requests per minute per key).
To go faster, lower it with
`ccxt_tiktape.tiktape({"apiKey": ..., "options": {"tiktapeRateLimit": 250}})`.

### Errors

| HTTP | CCXT error |
|---|---|
| 401 missing or invalid key | `AuthenticationError` |
| 403 data older than your key's history window | `PermissionDenied` |
| 429 rate limit or monthly quota | `RateLimitExceeded` |
| 400 unsupported market or parameter | `BadSymbol` / `BadRequest` |

## Funding, open interest, liquidations, wallets and MCP

This package serves only OHLCV from TikTape. The TikTape API covers 970+
Hyperliquid markets (perps including delisted ones, spot and HIP-3) and has more
datasets, which you call directly with the same Pro or free trial key:

| Dataset | Access | History |
|---|---|---|
| Hourly perp funding rates | `GET https://tiktape.xyz/api/v1/funding` | from 2023-05-12 |
| Perp open interest, 1m to 1d | `GET https://tiktape.xyz/api/v1/oi` | from 2023-05-20 (HIP-3 from 2026-12-11) |
| Liquidation fills, updated hourly | `GET https://tiktape.xyz/api/v1/liquidations` | from 2025-07-28 |
| Wallets: directory of 3.2M+ addresses, daily PnL, past leaderboards | `GET https://tiktape.xyz/api/v1/wallets` | from 2025-11-18 |
| All of these for AI agents | Remote MCP server `https://tiktape.xyz/mcp` | same as above |

```bash
curl -H "X-API-Key: $TIKTAPE_API_KEY" \
  "https://tiktape.xyz/api/v1/oi?coin=BTC&interval=1h&startTime=1767139200000&limit=24"

curl -H "X-API-Key: $TIKTAPE_API_KEY" \
  "https://tiktape.xyz/api/v1/liquidations?coin=BTC&startTime=1760130900000&limit=24"

curl -H "X-API-Key: $TIKTAPE_API_KEY" \
  "https://tiktape.xyz/api/v1/wallets/leaderboard?date=2026-06-30&window=30d&exclude_mm=true&limit=25"
```

Parameters and coverage: [API docs](https://tiktape.xyz/docs?utm_source=pypi&utm_medium=readme&utm_campaign=ccxt-tiktape). Candle Packs do
not include funding, open interest, liquidations or wallets. Liquidations up to 2026-12-20,
and wallet history from 2025-11-18 to 2026-12-20:
[Data: Hydromancer Reservoir (reservoir.hydromancer.xyz)](https://reservoir.hydromancer.xyz), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), re-partitioned, re-sorted and added up per wallet and day by TikTape.

## Freqtrade

Freqtrade cannot load third-party CCXT classes directly. Download candles with
this package and write them in Freqtrade's data format (for example
`user_data/data/hyperliquid/BTC_USDC_USDC-1m-futures.feather`), then backtest
from files.

## Guides & provider comparisons

- [TikTape Hyperliquid Historical Data API](https://tiktape.xyz/) & [API / MCP Docs](https://tiktape.xyz/docs) — $19/mo (14-day free trial) or one-time Candle Packs from $7
- [Hyperliquid 5,000-candle limit explained](https://tiktape.xyz/learn/hyperliquid-5000-candle-limit)
- [Hyperliquid S3 data traps (asset_ctxs, funding, Parquet)](https://tiktape.xyz/learn/hyperliquid-s3-traps)
- [Hyperliquid wallet history & past leaderboards API](https://tiktape.xyz/learn/hyperliquid-wallet-history)
- [Hyperliquid remote MCP server for AI agents (Claude Code)](https://tiktape.xyz/learn/historical-perp-data-api-ai-agents-mcp)
- [Hyperliquid historical data APIs compared (2027)](https://tiktape.xyz/compare/hyperliquid-ohlcv): [TikTape vs 0xArchive](https://tiktape.xyz/compare/0xarchive-alternative) · [TikTape vs Hyperdash](https://tiktape.xyz/compare/hyperdash-alternative) · [TikTape vs Tardis.dev](https://tiktape.xyz/compare/tardis-hyperliquid)

## Free sample dataset

BTC and ETH 1h/1d candles plus hourly funding (Aug-Oct 2026), CC-BY-4.0:
[download from GitHub releases](https://github.com/tiktape/ccxt-tiktape/releases/tag/sample-dataset-2026-11).

## Development

```bash
pip install -e ".[test]"
pytest
```

Releases are tagged `vX.Y.Z` and published to PyPI by GitHub Actions with trusted
publishing.

## License

MIT. Market data is subject to the [TikTape terms](https://tiktape.xyz/terms-and-conditions).
