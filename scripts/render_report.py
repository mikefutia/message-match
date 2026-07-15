#!/usr/bin/env python3
"""Render ./message-match-run/findings.json to a dark-mode dashboard.html (stdlib only)."""
import argparse
import html
import json
import sys
import webbrowser
from pathlib import Path

RUN_DIR = Path("./message-match-run")

VERDICT = {
    "tight":  ("TIGHT — scent holds", "#22c55e", "🟢"),
    "leaky":  ("LEAKY — fixable drift", "#f59e0b", "🟡"),
    "broken": ("BROKEN — the page betrays the ad", "#ef4444", "🔴"),
}
STATUS = {
    "match": ("#22c55e", "MATCH"),
    "drift": ("#f59e0b", "DRIFT"),
    "break": ("#ef4444", "BREAK"),
    "n/a":   ("#6b7280", "N/A"),
}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e5e7eb;font:15px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:40px 20px}
.wrap{max-width:1000px;margin:0 auto}
h1{font-size:26px;margin-bottom:4px}
.sub{color:#9ca3af;margin-bottom:28px;font-size:14px}
.pair{background:#111827;border:1px solid #1f2937;border-radius:16px;margin-bottom:30px;overflow:hidden}
.phead{display:flex;align-items:center;gap:24px;padding:22px 24px;border-bottom:1px solid #1f2937}
.gauge{flex:0 0 auto;width:120px;height:120px;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:700}
.gauge .score{font-size:38px;line-height:1}
.gauge .of{font-size:12px;color:#9ca3af;letter-spacing:.05em}
.pmeta{flex:1}
.pmeta .label{font-size:19px;font-weight:700;margin-bottom:6px}
.badge{display:inline-block;font-size:13px;font-weight:700;letter-spacing:.03em;padding:5px 12px;border-radius:99px}
.sidebyside{display:flex;gap:0;border-bottom:1px solid #1f2937}
.side{flex:1;padding:18px 22px}
.side.ad{border-right:1px solid #1f2937}
.side h3{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:#9ca3af;margin-bottom:10px}
.side .row{font-size:14px;margin-bottom:7px}
.side .row b{color:#6b7280;font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.05em;display:block}
.side a{color:#60a5fa;text-decoration:none;font-size:12px;word-break:break-all}
.body{padding:20px 24px}
.dim{margin-bottom:16px;background:#0f1520;border-radius:10px;overflow:hidden;border-left:3px solid}
.dimhead{display:flex;align-items:center;gap:12px;padding:11px 16px}
.dimhead .nm{font-weight:600;flex:1}
.dimhead .st{font-size:11px;font-weight:700;letter-spacing:.06em;padding:2px 9px;border-radius:99px}
.dimhead .pts{color:#9ca3af;font-size:13px;font-variant-numeric:tabular-nums}
.bar{height:6px;background:#1f2937}
.bar>span{display:block;height:100%}
.dimbody{padding:6px 16px 14px;font-size:14px}
.quote{display:flex;gap:10px;margin:6px 0}
.quote .k{flex:0 0 68px;color:#6b7280;font-size:11px;text-transform:uppercase;letter-spacing:.05em;padding-top:2px}
.quote .v{flex:1}
.quote.ad .v{color:#cbd5e1}
.quote.page .v{color:#cbd5e1}
.gap{color:#fca5a5;margin:8px 0 2px}
.fix{background:#052e16;border:1px solid #14532d;border-radius:8px;padding:9px 13px;margin-top:8px;font-size:14px}
.fix b{color:#4ade80}
.leak{background:#3f1d1d;border:1px solid #7f1d1d;border-radius:12px;padding:15px 20px;margin:6px 0 16px}
.leak h4{color:#fca5a5;font-size:12px;text-transform:uppercase;letter-spacing:.08em;margin-bottom:6px}
.rewrite{background:#052e16;border:1px solid #14532d;border-radius:12px;padding:16px 20px;margin-bottom:16px}
.rewrite h4{color:#4ade80;font-size:12px;text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px}
.rewrite .txt{font-size:17px;font-weight:600;color:#ecfdf5}
.qw{margin:4px 0 14px}
.qw h4{color:#9ca3af;font-size:12px;text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px}
.qw li{margin-left:20px;margin-bottom:5px}
.cavs{background:#0f1520;border:1px solid #1f2937;border-radius:10px;padding:13px 18px;color:#9ca3af;font-size:13px}
.cavs li{margin-left:18px;margin-bottom:4px}
.foot{text-align:center;color:#4b5563;font-size:12px;margin-top:30px}
"""


def esc(s):
    return html.escape(str(s or ""))


def gauge_color(score):
    if score >= 85:
        return "#22c55e"
    if score >= 60:
        return "#f59e0b"
    return "#ef4444"


def render_pair(p):
    score = int(p.get("match_score", 0))
    vlabel, vcolor, vicon = VERDICT.get(p.get("verdict", "leaky"), VERDICT["leaky"])
    gc = gauge_color(score)
    ad = p.get("ad", {})
    lp = p.get("landing_page", {})

    def rows(d, keys):
        out = []
        for k, lbl in keys:
            v = d.get(k)
            if v:
                out.append(f'<div class="row"><b>{lbl}</b>{esc(v)}</div>')
        return "".join(out)

    ad_rows = rows(ad, [("headline", "Headline"), ("primary_text", "Primary text"),
                        ("cta", "CTA"), ("offer", "Offer"), ("visual", "Visual")])
    url = esc(ad.get("destination_url", ""))
    if url:
        ad_rows += f'<div class="row"><b>Destination</b><a href="{url}">{url}</a></div>'
    pg_rows = rows(lp, [("hero_headline", "Hero headline"), ("subhead", "Subhead"),
                        ("primary_cta", "Primary CTA"), ("offer_shown", "Offer shown"),
                        ("lead_angle", "Lead angle"), ("page_type", "Page type")])
    lurl = esc(lp.get("url", ""))
    if lurl:
        pg_rows += f'<div class="row"><b>URL</b><a href="{lurl}">{lurl}</a></div>'

    dims = []
    for d in p.get("dimensions", []):
        sc, sl = STATUS.get(d.get("status", "n/a"), STATUS["n/a"])
        weight = d.get("weight", 0) or 0
        got = d.get("score", 0) or 0
        pct = int(round(100 * got / weight)) if weight else 0
        quotes = ""
        if d.get("ad_side"):
            quotes += f'<div class="quote ad"><div class="k">Ad</div><div class="v">“{esc(d["ad_side"])}”</div></div>'
        if d.get("page_side"):
            quotes += f'<div class="quote page"><div class="k">Page</div><div class="v">“{esc(d["page_side"])}”</div></div>'
        gap = f'<div class="gap">↳ {esc(d.get("gap"))}</div>' if d.get("gap") else ""
        why = f'<div style="color:#9ca3af;font-size:13px">{esc(d.get("why_it_costs"))}</div>' if d.get("why_it_costs") else ""
        fix = f'<div class="fix"><b>Fix:</b> {esc(d.get("fix"))}</div>' if d.get("fix") else ""
        dims.append(f"""
        <div class="dim" style="border-color:{sc}">
          <div class="dimhead">
            <span class="nm">{esc(d.get('name'))}</span>
            <span class="st" style="background:{sc}22;color:{sc}">{sl}</span>
            <span class="pts">{got}/{weight}</span>
          </div>
          <div class="bar"><span style="width:{pct}%;background:{sc}"></span></div>
          <div class="dimbody">{quotes}{gap}{why}{fix}</div>
        </div>""")

    leak = ""
    if p.get("biggest_leak"):
        leak = f'<div class="leak"><h4>💸 Biggest leak</h4>{esc(p["biggest_leak"])}</div>'
    rewrite = ""
    if p.get("hero_rewrite"):
        rewrite = f'<div class="rewrite"><h4>✍️ On-scent hero rewrite — paste this</h4><div class="txt">“{esc(p["hero_rewrite"])}”</div></div>'
    qw = ""
    if p.get("quick_wins"):
        items = "".join(f"<li>{esc(w)}</li>" for w in p["quick_wins"])
        qw = f'<div class="qw"><h4>Quick wins, highest leverage first</h4><ol>{items}</ol></div>'
    cavs = ""
    if p.get("caveats"):
        items = "".join(f"<li>{esc(c)}</li>" for c in p["caveats"])
        cavs = f'<div class="cavs"><b>Caveats</b><ul>{items}</ul></div>'

    return f"""
    <div class="pair">
      <div class="phead">
        <div class="gauge" style="border:6px solid {gc};color:{gc}">
          <span class="score">{score}</span><span class="of">/ 100</span>
        </div>
        <div class="pmeta">
          <div class="label">{esc(p.get('label', p.get('id')))}</div>
          <span class="badge" style="background:{vcolor}1f;color:{vcolor}">{vicon}&nbsp; {vlabel}</span>
        </div>
      </div>
      <div class="sidebyside">
        <div class="side ad"><h3>🎯 The ad</h3>{ad_rows}</div>
        <div class="side page"><h3>📄 The landing page</h3>{pg_rows}</div>
      </div>
      <div class="body">
        {leak}{rewrite}
        {''.join(dims)}
        {qw}{cavs}
      </div>
    </div>"""


def render(data):
    pairs = data.get("pairs", [])
    if pairs:
        avg = round(sum(int(p.get("match_score", 0)) for p in pairs) / len(pairs))
    else:
        avg = 0
    counts = {k: sum(1 for p in pairs if p.get("verdict") == k) for k in VERDICT}
    tiles = f"""
    <div style="display:flex;gap:14px;margin-bottom:30px;flex-wrap:wrap">
      <div class="side" style="flex:1;min-width:130px;background:#111827;border:1px solid #1f2937;border-radius:12px">
        <div style="font-size:30px;font-weight:700;color:{gauge_color(avg)}">{avg}</div>
        <div style="color:#9ca3af;font-size:12px;text-transform:uppercase;letter-spacing:.08em">avg match score</div></div>
      <div class="side" style="flex:1;min-width:130px;background:#111827;border:1px solid #1f2937;border-radius:12px">
        <div style="font-size:30px;font-weight:700;color:#22c55e">{counts['tight']}</div>
        <div style="color:#9ca3af;font-size:12px;text-transform:uppercase;letter-spacing:.08em">tight</div></div>
      <div class="side" style="flex:1;min-width:130px;background:#111827;border:1px solid #1f2937;border-radius:12px">
        <div style="font-size:30px;font-weight:700;color:#f59e0b">{counts['leaky']}</div>
        <div style="color:#9ca3af;font-size:12px;text-transform:uppercase;letter-spacing:.08em">leaky</div></div>
      <div class="side" style="flex:1;min-width:130px;background:#111827;border:1px solid #1f2937;border-radius:12px">
        <div style="font-size:30px;font-weight:700;color:#ef4444">{counts['broken']}</div>
        <div style="color:#9ca3af;font-size:12px;text-transform:uppercase;letter-spacing:.08em">broken</div></div>
    </div>"""
    body = "".join(render_pair(p) for p in pairs)
    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Message Match — {esc(data.get('brand'))}</title><style>{CSS}</style></head><body>
<div class="wrap">
  <h1>🧲 Message Match — {esc(data.get('brand'))}</h1>
  <div class="sub">{esc(data.get('product_context'))} · {esc(data.get('generated_on'))}</div>
  {tiles if len(pairs) > 1 else ''}
  {body}
  <div class="foot">Message match grades the ad-to-page seam — one lever on conversion, and the cheapest one to fix.</div>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args()
    src = RUN_DIR / "findings.json"
    if not src.exists():
        print(f"{src} not found — write findings.json first (schema in SKILL.md)", file=sys.stderr)
        sys.exit(1)
    data = json.loads(src.read_text())
    out = RUN_DIR / "dashboard.html"
    out.write_text(render(data))
    print(f"wrote {out}")
    if not args.no_open:
        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
