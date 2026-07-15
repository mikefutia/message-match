---
name: message-match
description: >
  Scores the "ad scent" between one Meta/Facebook/Instagram ad and the landing page
  it points to — the message-match continuity that decides whether a click converts
  or bounces. Drop in an ad (or pull the live one) plus its landing-page URL and it
  reads both, grades seven continuity dimensions (promise, offer, angle, CTA,
  audience, proof, visual), returns a Match Score /100 with a verdict — Tight / Leaky
  / Broken — and a line-by-line gap table: ad promise → page reality → fix, plus a
  rewritten hero headline that restores the scent. Trigger on "run message match",
  "message match my ad", "does my landing page match my ad", "ad scent check",
  "why is my landing page not converting", "audit my ad to landing page".
allowed-tools: Bash(python3 *) Read Write
---

# Message Match

**The problem this solves:** A DTC brand writes a scroll-stopping ad, wins the click — and then drops that click on a landing page that talks about something *slightly different*. The ad promised "clear skin in 14 days," the page leads with "meet our founder." The ad sold a 50%-off flash sale, the page shows full price. The ad hooked "for oily skin," the page is a generic homepage. The visitor feels a tiny jolt of *this isn't what I clicked* — and bounces. Nothing broke technically. The **scent** broke.

This gap has a name in conversion work: **message match** (Unbounce/Oli Gardner) or **ad scent** (the conversion-science idea that a visitor follows a continuous "trail" of promise, wording, and visuals from ad to page — and abandons the moment the trail goes cold). It is one of the most expensive, least-audited leaks in paid media: you pay full price for the click and then lose it on the doorstep. Media buyers obsess over the ad and the CPA and almost never grade the *seam* between them.

Message Match audits that seam. It reads your ad and your landing page, grades the continuity across seven dimensions, and returns:

- 🟢 **Tight (85–100)** — the scent holds; the page keeps the ad's promise.
- 🟡 **Leaky (60–84)** — real drift, but fixable; specific gaps called out.
- 🔴 **Broken (<60)** — the page betrays the ad; you're burning clicks you paid for.

The one script only renders the dashboard. **The scoring is model judgment**, grounded in what the ad and page actually say — quoted on both sides, every time. No API keys, no login, no pip installs; the renderer is Python 3 standard library only. Output goes to `./message-match-run/` in the current folder.

**Portability:** `${CLAUDE_SKILL_DIR}` means this skill's own folder — if that variable isn't set in your environment (e.g. claude.ai), use the path to the folder containing this SKILL.md. If you can't open a browser at the end, run the renderer with `--no-open` and hand the user `dashboard.html` as a downloadable file. If the session has no web access to fetch the landing page, stop and say so — a scent check graded from a guess about what the page says is not worth shipping.

## 0 — Intake: the ad and the page

You need two things: **the ad** and **the landing page it points to.**

**The ad.** Get it whichever way is available:
- **Pasted** — the user drops the ad copy in chat (headline, primary text, CTA, and a one-sentence description of the creative/visual). This is the default and needs no connectors.
- **A file** in the current folder (text/markdown/CSV of one or more ads).
- **Live from Meta** *(optional power-up)* — if a Meta Ads MCP is connected in the session, you may pull a real running ad and its creative: list the account's ads, let the user pick one, and read its headline, primary text, CTA, and destination URL directly. Only do this if the tools are already connected; never make it a requirement.

For each ad capture: **headline**, **primary text** (body), **CTA button**, **offer** (the specific deal, if any — "50% off first order", "free 2-week trial", "$29"), **visual** (one sentence on what the creative shows — product, person, on-image text, "as seen in" badges), and the **destination URL**.

**The landing page.** Use the ad's destination URL. If the user didn't give one, ask for it. One ad maps to one page per run; if they have several ad→page pairs, run them as separate entries — the pipeline is identical.

Also ask one context question: **what's the product and who's the target?** (1–2 sentences.) It changes what "on-scent" means — an ad targeting "moms over 40 with thinning hair" has a higher specificity bar than a broad brand-awareness ad.

Save the structured intake to `./message-match-run/pairs.json` (one entry per ad→page pair, each with an `id` like `pair-1` and a short human `label`).

## 1 — Fetch the landing page (with your web tools)

Most DTC landing pages are JS-rendered (Shopify, Replo, Unbounce, funnels), so a raw HTTP GET returns an empty shell. **Use a render-capable web tool.** If a JS-rendering scraper (Firecrawl or similar MCP) is connected, prefer it — it returns the real rendered copy. A built-in web fetch that executes the page works too.

For each page, capture and save to `./message-match-run/pages/<slug>.txt` (source URL on line 1):
- The **hero headline** (the first big H1/promise above the fold) and **subhead**.
- The **primary CTA** button text.
- Any **offer** actually shown on the page (banner, sticky bar, discount code, price).
- The **lead angle** — what the first screen is *about* (the story it opens with).
- **Proof elements** near the top (reviews, ratings, "clinically proven", press logos, guarantees).
- Whether the page is a **dedicated LP or a generic homepage/PDP** (homepages almost always leak scent).

If you can capture an **above-the-fold screenshot** with your tools, do it and note the visual impression — it feeds the visual-continuity dimension. If the page won't load at all, that is itself the finding of the run: a paid click landing on a dead or blank page. Record it and score accordingly.

## 2 — The scent check (this is your job, not a script's)

Read the ad and the fetched page fully. Then grade **seven continuity dimensions** — for each, quote the **ad side** and the **page side**, name the gap, and rate it:

- **match** — the page carries the ad's promise/wording/intent forward. Full points.
- **drift** — recognizable but weakened, buried, or reworded enough to cause hesitation. Partial.
- **break** — the page contradicts, drops, or ignores what the ad set up. Zero/near-zero.

| # | Dimension | Weight | What "match" means | The classic break |
|---|---|---|---|---|
| 1 | **Promise / headline** | 25 | The page's hero headline restates the ad's core promise in the visitor's first 3 seconds. | Ad promise nowhere above the fold; page opens on brand story or a different benefit. |
| 2 | **Offer** | 20 | The exact offer in the ad (discount, trial, price, bundle) is visible and identical on the page. | Ad says 50% off; page shows full price or a different/again-gated code. |
| 3 | **Angle / hook** | 20 | The page continues the *same story and mechanism* the ad led with. | Ad leads "sleep," page leads "energy"; ad leads problem, page leads features. |
| 4 | **CTA continuity** | 10 | The page's primary action matches the ad's CTA verb and expectation. | Ad "Shop the sale" → page's main button is "Learn more" / email signup. |
| 5 | **Audience specificity** | 10 | If the ad names a segment, the page speaks to that segment. | Ad "for oily skin"; page is a generic all-skin-types homepage. |
| 6 | **Proof continuity** | 10 | Claims the ad makes ("#1 rated", "clinically proven", "50k sold") are substantiated on the page. | Ad makes a strong claim; page shows no rating, no proof, no receipts. |
| 7 | **Visual continuity** | 5 | The page's look (hero image, product, colors, packaging) matches the creative the visitor just saw. | Ad is a bright UGC clip of the product; page hero is an unrelated lifestyle stock shot. |

Scoring rules:
- Score each dimension as a fraction of its weight: **match = full**, **drift ≈ half**, **break ≈ 0** (use judgment for in-between). Sum to the **Match Score /100**.
- Verdict from the total: **≥85 tight · 60–84 leaky · <60 broken**. But a **break on dimension 1 (promise) or 2 (offer) caps the verdict at Leaky at best** even if the total is high — those two are the load-bearing beams of scent; a broken promise or a vanished discount bounces visitors regardless of how well the rest matches. Note that cap in the caveats when you apply it.
- **Quote both sides.** A gap you can't show — "ad says X" next to "page says Y" — is not a finding. Drop it.
- If a dimension doesn't apply (e.g., the ad makes no specific offer, or you have no visual), mark it `n/a`, redistribute its weight proportionally across the applicable dimensions, and say so. Never penalize a page for failing to match something the ad never set up.

**Calibration — where the money actually leaks:**
- **Promise and offer are ~half the score for a reason.** They are what the visitor is chasing. A gorgeous page that never restates the ad's promise still bounces.
- **Homepages are scent-killers.** If a specific ad points at a generic homepage or a bare PDP, that's rarely a "tight" — the visitor has to re-find the thing they were promised.
- **Drift is the silent one.** Outright contradictions are easy to spot; the expensive leaks are the near-misses — the promise is *technically* on the page but three scrolls down, reworded, easy to miss. Grade those honestly as `drift`, not `match`.
- **Don't over-flag.** A confident, specific ad landing on a focused page that keeps the promise is a genuine Tight — say so plainly. Inflating leaks to look thorough trains the user to ignore the tool.

## 3 — Write `./message-match-run/findings.json`

One object per ad→page pair, in EXACTLY this schema:

```json
{
  "brand": "Brand Name",
  "generated_on": "YYYY-MM-DD",
  "product_context": "what's sold + who it targets, echoed back",
  "pairs": [{
    "id": "pair-1",
    "label": "short human label (e.g. 'Flash sale ad → homepage')",
    "ad": {"headline": "", "primary_text": "", "cta": "", "offer": "", "visual": "", "destination_url": ""},
    "landing_page": {"url": "", "hero_headline": "", "subhead": "", "primary_cta": "", "offer_shown": "", "lead_angle": "", "page_type": "dedicated LP | homepage | PDP"},
    "match_score": 0,
    "verdict": "tight|leaky|broken",
    "dimensions": [{
      "name": "Promise / headline",
      "weight": 25,
      "status": "match|drift|break|n/a",
      "score": 0,
      "ad_side": "the ad's promise, quoted verbatim",
      "page_side": "what the page delivers above the fold, quoted verbatim",
      "gap": "the disconnect in one sentence",
      "fix": "the specific change that closes it",
      "why_it_costs": "how this leak loses the click"
    }],
    "biggest_leak": "the single most costly scent break in one sentence",
    "hero_rewrite": "a rewritten landing-page hero headline that restates the ad's promise and restores the scent",
    "quick_wins": ["ordered list of the highest-leverage fixes"],
    "caveats": ["honest limits — verdict cap applied, no visual, page half-rendered, homepage not a true LP, etc."]
  }]
}
```

- Include all seven dimensions in `dimensions` (use `n/a` where one doesn't apply). Verdict = the banded total, with the promise/offer cap from step 2 applied.
- `hero_rewrite` is always useful — even a Tight page usually has a sharper on-scent headline. Provide one.
- `caveats` is mandatory per pair. Always include the honest frame: *"Message match is one lever on conversion, not the whole funnel — price, product, page speed, and traffic quality all move the number too. This grades the ad-to-page seam, which is the cheapest of those to fix."* Plus any run-specific limits.

## 4 — Render the dashboard

```
python3 ${CLAUDE_SKILL_DIR}/scripts/render_report.py
```

Reads `findings.json`, writes `./message-match-run/dashboard.html` (dark mode: a big Match Score gauge and verdict banner per pair, the ad and the page shown side by side, a weighted bar for each of the seven dimensions colored match/drift/break, each dimension's ad-side vs page-side quotes with the gap and the fix, the biggest-leak callout, and the hero rewrite in a "paste this" block), and opens it.

## 5 — Report in chat

Close with: the headline number (**Match Score X/100 — verdict**); the **single biggest leak** stated as ad-side vs page-side ("your ad promises _____, your page opens on _____"); the **one fix that moves the score most** (usually the hero rewrite); and the honest one-liner — *"you already paid for the click; this is the cheapest conversion lift on the page because you're not buying more traffic, you're keeping the traffic you bought."*

---

## Notes
- **Zero API keys, no ad-platform login required.** The ad is pasted (or optionally pulled if a Meta MCP already happens to be connected); the page is fetched with your built-in web tools; the renderer is stdlib Python.
- **The judgment is the product.** The script only draws the dashboard. The scent scoring, the two-sided quotes, and the rewrite are model reasoning — never outsource the call to a keyword match.
- **Quote both sides, always.** Every finding shows the ad's words next to the page's words. That side-by-side *is* the insight; without it there's nothing to fix.
- **Message match ≠ the whole funnel.** Be honest in the report: this grades one seam. It's the highest-ROI seam to fix because closing it costs a copy change, not more ad spend — but it won't rescue a bad offer or a broken checkout, and the output should never imply it will.
- **Tone:** a conversion strategist who respects the ad. The goal is to make the *page keep the ad's promise*, not to rewrite the brand. Every leak ships with the specific line that closes it.
