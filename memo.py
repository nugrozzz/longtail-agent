#!/usr/bin/env python3
"""Long Tail track #1 — token due-diligence memo (core built 4 Dec 2026, v0.3 8 Dec 2026).

Read-only, no wallet, no key required. Sources:
  - DexScreener tokens/v1 (tanpa key) -> pair utama, harga, likuiditas, txns
  - RugCheck v1 report (publik, tanpa key) -> mint/freeze authority, top holders, risks
  - CoinGecko market_chart 30 hari (endpoint publik, tanpa key; diuji 5 Des 2026:
    HTTP 200, 721 titik) -> histori harga utama. GeckoTerminal OHLCV jadi fallback.
    Analyst key (form tutup 12 Des) menaikkan limit, bukan lagi pemblokir.
    Optional: set env COINGECKO_API_KEY (header x-cg-pro-api-key) bila key sudah ada.
Verdict rules are exactly the sol_scanner rules (see custom-skills/sol_scanner/SKILL.md):
  Avoid: liq < $50K | 1h sells > 1.3x 1h buys (min 20 txns) | h24 <= -20% | pair age < 30 min
  Caution: h24 >= +200% or h1 >= +50% (parabolic) | pair age < 6 h | liq < $150K (3x filter)
  Worth Watching: everything else, no red flags on the snapshot.
Usage: python3 memo.py <solana-mint> [--out memos/NAME.md]
Output language switched to English in v0.3 (8 Dec 2026) for the hackathon judges;
rules and numbers are unchanged from v0.1/v0.2.
"""
import json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
MIN_LIQ = 50_000.0
HEADERS = {"User-Agent": "longtail-memo/0.3 (read-only research)"}

def cg_headers():
    h = dict(HEADERS)
    key = os.environ.get("COINGECKO_API_KEY")
    if key:
        h["x-cg-pro-api-key"] = key  # Analyst key from the CoinGecko form (closes 12 Dec)
    return h

def get_json_headers(url, headers):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode()), r.status
    except urllib.error.HTTPError as e:
        return {"_http_error": e.code}, e.code
    except Exception as e:
        return {"_error": str(e)}, 0

def coingecko_history(mint):
    """Histori harga 30 hari via CoinGecko public API (tanpa key).
    Mengembalikan dict ringkasan atau None bila tidak tersedia."""
    url = (f"https://api.coingecko.com/api/v3/coins/solana/contract/{mint}"
           f"/market_chart?vs_currency=usd&days=30")
    data, st = get_json_headers(url, cg_headers())
    if st in (401, 403) and os.environ.get("COINGECKO_API_KEY"):
        # Key header may be the wrong kind -> retry without a key (public limits).
        data, st = get_json(url)
    prices = data.get("prices") if isinstance(data, dict) else None
    if not prices or len(prices) < 2:
        return None
    pts = [(t, float(p)) for t, p in prices if p]
    p0, p1 = pts[0][1], pts[-1][1]
    last_ts = pts[-1][0]
    week = [p for t, p in pts if t >= last_ts - 7 * 86400 * 1000]
    hi = max(p for _, p in pts)
    lo = min(p for _, p in pts)
    return {
        "n": len(pts),
        "change30": (p1 / p0 - 1) * 100,
        "change7": (p1 / week[0] - 1) * 100 if len(week) >= 2 else None,
        "high30": hi, "low30": lo,
        "drawdown_from_high": (p1 / hi - 1) * 100,
        "start": p0, "end": p1,
    }

def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode()), r.status
    except urllib.error.HTTPError as e:
        return {"_http_error": e.code}, e.code
    except Exception as e:
        return {"_error": str(e)}, 0

def fmt_usd(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "-"
    if x >= 1e9: return f"${x/1e9:.2f}B"
    if x >= 1e6: return f"${x/1e6:.2f}M"
    if x >= 1e3: return f"${x/1e3:.1f}K"
    return f"${x:.2f}"

def main():
    if len(sys.argv) < 2:
        print("usage: python3 memo.py <solana-mint> [--out file.md]", file=sys.stderr); return 2
    mint = sys.argv[1]
    out = None
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    now = datetime.now(WIB)
    now_utc = datetime.now(timezone.utc)

    pairs, st = get_json(f"https://api.dexscreener.com/tokens/v1/solana/{mint}")
    if not isinstance(pairs, list) or not pairs:
        print(f"DexScreener failed / token not found (HTTP {st}): {str(pairs)[:200]}", file=sys.stderr); return 1
    sol_pairs = [p for p in pairs if p.get("chainId") == "solana"]
    sol_pairs.sort(key=lambda p: (p.get("liquidity") or {}).get("usd") or 0, reverse=True)
    main_pair = sol_pairs[0]
    liq = (main_pair.get("liquidity") or {}).get("usd") or 0
    pc = main_pair.get("priceChange") or {}
    tx = main_pair.get("txns") or {}
    h1 = tx.get("h1") or {}
    buys1h, sells1h = h1.get("buys") or 0, h1.get("sells") or 0
    created = main_pair.get("pairCreatedAt")
    age_min = (now_utc.timestamp()*1000 - created)/60000 if created else None
    base = main_pair.get("baseToken") or {}
    symbol = base.get("symbol") or "?"
    name = base.get("name") or "?"

    # --- kategori sol_scanner ---
    flags = []
    if liq < MIN_LIQ: flags.append(("Avoid", f"liquidity ${liq:,.0f} below the ${MIN_LIQ:,.0f} filter"))
    if buys1h + sells1h >= 20 and sells1h > 1.3 * max(buys1h, 1):
        flags.append(("Avoid", f"1h sell pressure dominates: {sells1h} sells vs {buys1h} buys"))
    if (pc.get("h24") or 0) <= -20: flags.append(("Avoid", f"24h price change {pc.get('h24')}% (<= -20%)"))
    if age_min is not None and age_min < 30: flags.append(("Avoid", f"pair age {age_min:.0f} minutes (< 30 min)"))
    if (pc.get("h24") or 0) >= 200 or (pc.get("h1") or 0) >= 50:
        flags.append(("Caution", f"parabolic move: h24 {pc.get('h24')}% / h1 {pc.get('h1')}%"))
    if age_min is not None and age_min < 360: flags.append(("Caution", f"pair age {age_min/60:.1f} hours (< 6 h)"))
    if liq < 3 * MIN_LIQ: flags.append(("Caution", f"thin liquidity: ${liq:,.0f} < 3x the filter (${3*MIN_LIQ:,.0f})"))
    if any(f[0] == "Avoid" for f in flags): category = "Avoid"
    elif flags: category = "Caution"
    else: category = "Worth Watching"

    # --- RugCheck (security + holder concentration) ---
    rc, rc_st = get_json(f"https://api.rugcheck.xyz/v1/tokens/{mint}/report")
    rc_lines, rc_score = [], None
    if isinstance(rc, dict) and "risks" in rc:
        rc_score = rc.get("score")
        top = rc.get("topHolders") or []
        if top:
            top10 = sum(float(h.get("pct", 0) or 0) for h in top[:10])
            rc_lines.append(f"Top 10 holders: {top10:.1f}% of supply")
        rc_lines.append(f"Mint authority: {rc.get('token', {}).get('mintAuthority') or 'none'}")
        rc_lines.append(f"Freeze authority: {rc.get('token', {}).get('freezeAuthority') or 'none'}")
        risks = [r for r in (rc.get("risks") or []) if r.get("level") in ("warn", "danger")]
        for r in risks[:5]:
            rc_lines.append(f"Risk [{r.get('level')}]: {r.get('name')} — {r.get('description','')[:110]}")
        if not risks: rc_lines.append("RugCheck warn/danger risks: none")
    else:
        rc_lines.append(f"RugCheck unavailable at snapshot time (HTTP {rc_st})")

    # --- Histori harga: CoinGecko dulu (utama), GeckoTerminal fallback ---
    cg = coingecko_history(mint)
    if cg:
        ch7 = f"{cg['change7']:+.1f}%" if cg["change7"] is not None else "-"
        ohlcv_line = (f"CoinGecko 30 days ({cg['n']} points, hourly prices): "
                      f"30d change {cg['change30']:+.1f}%, 7d {ch7}, "
                      f"30d high ${cg['high30']:.3g}, 30d low ${cg['low30']:.3g}, "
                      f"drawdown from high {cg['drawdown_from_high']:.1f}%. "
                      f"Analyst key {'set (env)' if os.environ.get('COINGECKO_API_KEY') else 'not used — public endpoint, demo limits'}.")
    else:
        ohlcv, oh_st = get_json(
            f"https://api.geckoterminal.com/api/v2/networks/solana/tokens/{mint}/ohlcv/day?aggregate=1&limit=30")
        if isinstance(ohlcv, dict) and "data" in ohlcv and ohlcv["data"].get("attributes", {}).get("ohlcv_list"):
            rows = ohlcv["data"]["attributes"]["ohlcv_list"]
            ohlcv_line = f"GeckoTerminal daily OHLCV available: {len(rows)} candles (last 30 days)"
        else:
            ohlcv_line = (f"Price history NOT available at snapshot time "
                          f"(CoinGecko + GeckoTerminal both failed; GeckoTerminal HTTP {oh_st}) — "
                          "re-run before using this memo.")

    # --- comparables: pair lain token yang sama, DEX berbeda (via search; tokens/v1 hanya mengembalikan 1 pair) ---
    comp_lines = []
    search, _ = get_json(f"https://api.dexscreener.com/latest/dex/search?q={mint}")
    if isinstance(search, dict) and isinstance(search.get("pairs"), list):
        others = [p for p in search["pairs"]
                  if (p.get("baseToken") or {}).get("address") == mint
                  and p.get("pairAddress") != main_pair.get("pairAddress")]
        others.sort(key=lambda p: (p.get("liquidity") or {}).get("usd") or 0, reverse=True)
        for p in others[:3]:
            comp_lines.append(f"- {p.get('dexId')} — liquidity {fmt_usd((p.get('liquidity') or {}).get('usd'))}, "
                              f"h24 {((p.get('priceChange') or {}).get('h24'))}%, vol h24 {fmt_usd((p.get('volume') or {}).get('h24'))}")
    if not comp_lines: comp_lines = ["- No other pairs for this token on DexScreener."]

    age_str = f"{age_min/60:.1f} hours" if age_min and age_min >= 60 else (f"{age_min:.0f} minutes" if age_min is not None else "-")
    memo = f"""# Memo Due-Diligence — {name} (${symbol})
Snapshot: {now.strftime('%d %b %Y %H:%M')} WIB (CoinGecko + DexScreener + RugCheck, read-only)
Mint: `{mint}` — Main pair: {main_pair.get('dexId')} ({main_pair.get('pairAddress','')[:12]}…)

## Verdict: {category}
Reasons (sol_scanner rules):
"""
    memo += "".join(f"- [{lvl}] {txt}\n" for lvl, txt in flags) if flags else "- No red flags on this snapshot.\n"
    memo += f"""
## Key figures
- Price: ${main_pair.get('priceUsd')} | FDV {fmt_usd(main_pair.get('fdv'))} | Market cap {fmt_usd(main_pair.get('marketCap'))}
- Main-pair liquidity: {fmt_usd(liq)} | Pair age: {age_str}
- Price change: 5m {pc.get('m5')}% | 1h {pc.get('h1')}% | 6h {pc.get('h6')}% | 24h {pc.get('h24')}%
- Transactions 1h: {buys1h} buys / {sells1h} sells | 24h volume: {fmt_usd((main_pair.get('volume') or {}).get('h24'))}

## Security & holders (RugCheck{' — raw score ' + str(rc_score) + ' (raw number, not a verdict)' if rc_score is not None else ''})
"""
    memo += "".join(f"- {l}\n" for l in rc_lines)
    memo += f"""
## Price history (CoinGecko)
- {ohlcv_line}

## Comparable pairs (same token, other DEXes)
"""
    memo += "\n".join(comp_lines) + "\n"
    memo += """
## Notes
- This is a screening memo, not a buy recommendation. It is a point-in-time snapshot — re-run before any decision.
- Price history: CoinGecko market_chart, 30 days (public endpoint; optional Analyst key via env COINGECKO_API_KEY — raises limits, not a blocker).
- Data attribution: price history by the CoinGecko API; pair data by DexScreener; security & holder data by RugCheck.
"""
    if out:
        with open(out, "w") as f: f.write(memo)
        print(f"memo written: {out}")
    print(memo)
    print(f"VERDICT={category}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
