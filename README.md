# Message Match 🧲

**You already paid for the click. Are you keeping it?**

Message Match scores the **"ad scent"** between one Meta/Facebook/Instagram ad and the
landing page it points to — the message-match continuity that decides whether a click
converts or bounces on the doorstep. Drop in your ad and its landing-page URL; it reads
both, grades seven continuity dimensions, and hands you a verdict:

- 🟢 **Tight (85–100)** — the scent holds; the page keeps the ad's promise
- 🟡 **Leaky (60–84)** — real drift, but fixable; the exact gaps called out
- 🔴 **Broken (<60)** — the page betrays the ad; you're burning clicks you paid for

Every finding shows the **ad's words next to the page's words**, the gap between them,
and the specific fix — plus a rewritten hero headline that restores the scent, and a
dark-mode dashboard with a Match Score gauge for each ad→page pair.

## Why this matters

Media buyers pour hours into the ad and the CPA and almost never grade the *seam*
between the ad and the page. That seam is one of the most expensive, least-audited
leaks in paid media: the ad promises "clear skin in 14 days," the page opens on "meet
our founder"; the ad sells a 50%-off sale, the page shows full price; the ad hooks "for
oily skin," the page is a generic homepage. Nothing broke technically — the *scent*
broke, and the visitor you paid for bounced.

Closing that gap is the cheapest conversion lift on the page, because you're not buying
more traffic — you're keeping the traffic you already bought.

## The seven dimensions

| Dimension | Weight |
|---|---|
| Promise / headline | 25 |
| Offer | 20 |
| Angle / hook | 20 |
| CTA continuity | 10 |
| Audience specificity | 10 |
| Proof continuity | 10 |
| Visual continuity | 5 |

A break on **promise** or **offer** — the two things the visitor is actively chasing —
caps the verdict at Leaky no matter how well the rest matches.

## What you need

- Claude (Desktop, claude.ai, or Claude Code)
- Your ad copy — pasted into chat (headline, primary text, CTA, offer, one line on the visual)
- The landing-page URL the ad points to

**No API keys. No ad-platform login. No installs.** The page is fetched with Claude's
web tools; the renderer is Python 3 standard library only. *(Optional: if a Meta Ads MCP
is already connected, it can pull a live running ad for you — but it's never required.)*

## Quick start

1. Install the skill:
   - **Claude Desktop / claude.ai:** Settings → Capabilities → Skills → upload the skill zip
   - **Claude Code:** clone this repo into your skills folder:
     ```
     git clone https://github.com/mikefutia/message-match.git ~/.claude/skills/message-match
     ```
2. Start a new chat and say: **"run message match"**
3. Paste your ad + landing-page URL (or try `sample-run.md` for an instant demo).
4. Get your Match Score, gap table, hero rewrite, and dashboard.

## What it will not do

- Fix your whole funnel. This grades the ad-to-page seam — a real lever, but price,
  product, page speed, and traffic quality move conversion too. Treat the score as
  "how much of the click am I keeping," not "how good is my page overall."
- Read text out of your ad image — describe the creative in a sentence instead.
- Replace a real A/B test. It tells you where the scent leaks and how to close it; your
  account tells you how much that was worth.

---

## Credit

Built by [Mike Futia](https://x.com/mikefutia) for **[SCALE AI](https://www.skool.com/scale-ai/about)** — the community where I drop a system like this most weeks: a real tool for DTC brands and creative agencies, how it works, and how to build it yourself. Members also get **CreativeOS**, where tools like this are wired into a full brand brain your whole team shares.

→ [skool.com/scale-ai/about](https://www.skool.com/scale-ai/about)

## License

[MIT](LICENSE) © 2026 SCALE AI / Mike Futia
