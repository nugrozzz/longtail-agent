# Demo Video Script — Long Tail Token Due-Diligence Agent

**Target length: ≤ 3:00.** Format: screen recording of a terminal (OBS /
built-in recorder) + voiceover or captions. Also works as a rendered
terminal-style video: type the commands, let the real output appear.
Narration below is written to be spoken at a natural pace (~130 wpm);
total ≈ 360 words ≈ 2:45.

Setup before recording: terminal at a readable font size (16–18pt),
repo folder open, these two mints on a sticky note:

- BONK: `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- WIF: `EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm`

---

## Shot list + narration

### 0:00–0:20 — The problem (title card or terminal, idle)
**On screen:** Title: "Long Tail — Token Due-Diligence Agent". Then a
token page / chart of any Solana memecoin, messy and information-dense.
**Narration:**
> "Every day, thousands of Solana tokens launch, and most research tools
> either drown you in charts or just say 'trust me'. I built an agent
> that does the boring first pass for you — and shows its work."

### 0:20–0:55 — Run #1: BONK, live
**On screen:** Terminal. Type and run:
`python3 memo.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --out memos/BONK.md`
Let the full memo print. Highlight the verdict line.
**Narration:**
> "You give it one thing — a Solana mint address. One command, no
> wallet, no keys, nothing to install beyond Python. A few seconds
> later you get a one-page memo. For BONK, today's verdict is: Avoid.
> And unlike a black-box score, the memo tells you exactly why — in the
> last hour there were 242 sells against 141 buys. Sellers are in
> control right now."

*(Use the real numbers from your recording run — they will differ
slightly; read what is on screen.)*

### 0:55–1:35 — Walk the memo (CoinGecko section front and centre)
**On screen:** Scroll the memo slowly: Key figures → Price history
(CoinGecko) → Security & holders. Pause on the CoinGecko line.
**Narration:**
> "Every number is live and traceable. The price history comes from the
> CoinGecko API — thirty days of hourly prices, compressed into what a
> human actually needs: BONK is down about thirty percent in thirty
> days, and thirty-three percent below its thirty-day high. The
> security section reads the chain itself: mint and freeze authority
> are gone — good — the top ten holders sit at forty-one percent, and
> there's one warning, mutable metadata. Nothing hidden, nothing
> invented."

### 1:35–2:15 — Run #2: WIF, and the flip story
**On screen:** Run:
`python3 memo.py EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm --out memos/WIF.md`
Show the verdict. Then briefly show `memos/BONK-2026-12-04.md` next to
today's BONK memo (split screen or quick switch).
**Narration:**
> "Same agent, second token — dogwifhat. Deep liquidity, three point
> four million dollars, but the same story this hour: eighty-five
> sells, twenty-seven buys. Avoid. And this is the part I like most:
> on December fourth, this same agent called BONK 'Worth Watching'.
> The market changed, so the verdict changed. It's a snapshot with a
> timestamp, not a promise — and it says that on the memo itself."

### 2:15–2:45 — How it works (30 seconds, no fluff)
**On screen:** README sections "How CoinGecko API is used" and
"How Solana is used", or a simple diagram: mint → CoinGecko +
DexScreener + RugCheck → memo.
**Narration:**
> "Under the hood it's one Python file, standard library only.
> CoinGecko provides the price history, DexScreener the Solana pair
> data, RugCheck the security flags — judged by a short list of fixed,
> public rules. Read-only by design: it will never ask for your wallet,
> because a research tool shouldn't."

### 2:45–3:00 — Close
**On screen:** Repo README top / title card with repo link.
**Narration:**
> "Long Tail: one command, one honest memo. The code, the rules and
> dated sample memos are all in the repo — run it on any Solana token
> and check my numbers. Thanks for watching."

---

## Recording notes

- **Rehearse the two runs once off-camera.** Live API calls take
  ~5–25 s each; either leave the pause in (it proves it's live) or trim
  it in the edit — don't fake the output.
- **Read the numbers that are actually on your screen**, not the ones
  in this script — the script's figures are from the 8 Dec test runs
  and will have moved.
- Keep the full memo on screen for at least 3–4 seconds at the end of
  shot 2 so judges can pause and read it.
- Captions on (auto-captions are fine) — several judges watch muted.
- Upload unlisted/public to YouTube, Loom or X; the link must be
  viewable by anyone with the link.
