# Long Tail — Token Due-Diligence Agent

**One command in, one honest memo out.** Give the agent a Solana token mint
address and it writes a one-page due-diligence memo: a verdict
(**Avoid / Caution / Worth Watching**) with the reason for every flag, key
figures, 30 days of price history, security & holder checks, and comparable
pairs — every number pulled live from public APIs at run time, nothing
invented, nothing cached from a demo script.

Built for the **Superteam Earn × CoinGecko "Long Tail: AI Agents with
CoinGecko Data"** hackathon, track: token due-diligence agent.

- **Read-only by design.** No wallet, no signing, no trading, no keys
  required. It screens tokens; it never touches funds.
- **Zero dependencies.** A single Python file, standard library only.

## Quickstart

Requirements: Python 3.9+ (standard library only — nothing to install).

```bash
git clone <this-repo>
cd longtail-repo

# BONK (dogwifhat / WIF works the same way — any Solana mint does)
python3 memo.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --out memos/BONK.md
python3 memo.py EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm --out memos/WIF.md
```

Without `--out`, the memo is printed to stdout. Exit code is 0 on success.

Optional: copy `.env.example` to `.env` / export `COINGECKO_API_KEY` if you
have a CoinGecko Analyst key (hackathon builders: claim the complimentary
one from the access form in the listing before 12 Dec 2026, 23:59 UTC).
**The agent works without it** — the key only raises CoinGecko rate limits.
Never commit a real key.

## What a memo contains

| Section | Source |
|---|---|
| Verdict + reasons | fixed screening rules (below), applied to live data |
| Key figures (price, FDV, liquidity, 1h buy/sell, 24h volume) | DexScreener |
| Price history: 30d / 7d change, 30d high & low, drawdown from high | **CoinGecko API** |
| Security & holders: mint/freeze authority, top-10 holder share, risk flags | RugCheck |
| Comparable pairs (same token on other DEXes) | DexScreener |

### The verdict rules (fixed, transparent, no ML black box)

- **Avoid** — main-pair liquidity < $50K · 1h sells > 1.3× 1h buys
  (min 20 txns) · 24h change ≤ −20% · pair younger than 30 minutes
- **Caution** — parabolic move (24h ≥ +200% or 1h ≥ +50%) · pair younger
  than 6 hours · liquidity < $150K
- **Worth Watching** — none of the above on this snapshot

A memo is a point-in-time snapshot, **not** a buy recommendation — the
memo says so itself, and re-running it later can legitimately change the
verdict. That already happened during development: BONK was
*Worth Watching* on 4 Dec, then flipped to *Avoid* on 5 Dec and 8 Dec when
1h sell pressure took over (242 sells vs 141 buys on 8 Dec). The dated
sample memos in [`memos/`](memos/) show all three runs.

## How CoinGecko API is used

CoinGecko is the agent's **price-history layer** — the part that turns a
one-second quote into a trend a human can judge.

- **Endpoint:** `GET /api/v3/coins/solana/contract/{mint}/market_chart?vs_currency=usd&days=30`
  — hourly price points for the last 30 days (721 points in our test runs).
- **What the agent computes from it:** 30-day % change, 7-day % change,
  30-day high, 30-day low, and drawdown from the 30-day high. These five
  numbers appear in every memo's "Price history (CoinGecko)" section and
  are quoted in the demo.
- **Key handling:** no key is required — the public endpoint is used by
  default. If `COINGECKO_API_KEY` is set in the environment, it is sent as
  the `x-cg-pro-api-key` header (Analyst plan = higher limits). If the key
  header is rejected (401/403), the agent automatically retries keyless
  instead of failing.
- **Fallback:** if CoinGecko is unreachable, the agent tries
  GeckoTerminal daily OHLCV; if that also fails, the memo states plainly
  that history was unavailable at snapshot time rather than guessing.
- **Attribution:** price-history data is attributed to the CoinGecko API
  in every memo ("Data attribution: price history by the CoinGecko API").

## How Solana is used

Solana is the chain this agent works on — all of its market and security
data is Solana onchain data, addressed by mint:

- **Input is a Solana mint address** (SPL token). Everything downstream is
  resolved from that one address.
- **DexScreener (Solana pairs):** the token's Solana DEX pairs are
  fetched and filtered to `chainId == "solana"`; the deepest-liquidity
  pair becomes the main pair (price, liquidity, transaction counts, pair
  age). A search pass finds the same mint's pairs on other Solana DEXes
  (Raydium, Orca, Meteora, …) as comparables.
- **RugCheck (Solana token report):** mint authority and freeze authority
  status, top-10 holder concentration, and warn/danger risk flags for
  that Solana mint.
- **Deliberately not used:** no wallet connection, no transaction
  signing, no swaps. The hackathon FAQ says an agent does not have to
  trade — this one is a research agent, and staying read-only is a safety
  feature, not a missing feature.

## Screenshots

Rendered captures of real runs on 8 Dec 2026 (a CLI has no UI — these are
its actual outputs; the demo video shows the runs live):

![Two live runs](docs/screenshot-run.png)

![Full BONK memo, 8 Dec 2026](docs/screenshot-memo.png)

## Demo

- Demo script (shot list + narration, ≤3 minutes): [`DEMO-SCRIPT.md`](DEMO-SCRIPT.md)
- Sample outputs: [`memos/`](memos/) — BONK on 4, 5 and 8 Dec (verdict
  flip included), WIF on 8 Dec.
- Demo video: _link added at submission (YouTube/Loom/X, ≤3 min)._

## What was built from 1 Dec onwards

The whole agent was built inside the hackathon window:

- **4 Dec — v0.1:** core memo CLI (DexScreener pairs + RugCheck security /
  holders + the fixed verdict rules). First live test on BONK.
- **5 Dec — v0.2:** CoinGecko price-history layer added as the primary
  history source (public endpoint verified live: 721 hourly points over
  30 days), GeckoTerminal demoted to fallback.
- **8 Dec — v0.3:** output switched to English, explicit per-source data
  attribution added to every memo, final tests on BONK and WIF.

## Honest limitations

- RugCheck's numeric score is printed raw and labelled as such — its
  scale is not documented well enough to turn into a verdict, so the
  agent doesn't pretend otherwise.
- "Comparables" are the same token's pairs on other DEXes, not
  same-category peers; the memo labels them exactly that way.
- GeckoTerminal (the fallback) rate-limits aggressively; CoinGecko is
  the reliable path.
- One snapshot can be gamed by one volatile hour. The rules are a
  screen, not an oracle — the memo is a starting point for a human's own
  research.

## License

MIT — see [`LICENSE`](LICENSE).

_Data: price history by the [CoinGecko API](https://www.coingecko.com/en/api);
pair data by DexScreener; security & holder data by RugCheck._
