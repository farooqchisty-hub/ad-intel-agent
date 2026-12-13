"""Build the Ad Studio video concepts + storyboards review page.

python3 build.py  ->  index.html
House rules: no em or en dashes, no asterisks anywhere in the output.
"""
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from explainers import FLOW, COMMON, COST_EXPLAINER, EXPLAINERS  # noqa: E402
from sitcoms import SITCOM_RESEARCH, SITCOM_COMMON, COST_SITCOM, SITCOMS  # noqa: E402
from research import DEEPSTASH  # noqa: E402

e = html.escape


def _secs(t):
    a, b = t.split("-")
    f = lambda x: int(x.split(":")[0]) * 60 + int(x.split(":")[1])
    return f(b) - f(a)


def _tc(s):
    s = round(s)
    return f"{s // 60}:{s % 60:02d}"


def retime(c, kind):
    """Set each panel's length from its spoken words so no line is rushed.

    Narration about 3.0 words a second (the Deepstash narrators run 2.5 to 3.2), dialogue about 2.9, plus breaths between
    speakers, a written pause where the delivery asks for one, and room for every
    laugh, aww or ooh after a line. Title and sponsor panels keep their length.
    """
    wps = 3.0 if kind == "explainer" else 2.9
    out, t = [], 0.0
    for p in c["panels"]:
        p = list(p)
        line = p[2]
        if line.startswith("(no line)"):
            d = _secs(p[0])
        else:
            spoken = re.sub(r"\([^)]*\)", "", line)
            spoken = re.sub(r"\b[A-Z]{3,}:", "", spoken)
            words = len(spoken.split())
            d = words / wps + 0.3
            d += 0.4 * line.count(" / ")
            if re.search(r"silence|full beat|a beat before", p[3]):
                d += 1.0
            if kind == "sitcom" and re.search(r"[Ll]augh|aww|ooh|[Aa]pplause", p[5]):
                d += 1.2
            d = max(d, 3.0 if kind == "explainer" else 2.0)
        start = t
        t += d
        p[0] = f"{_tc(start)}-{_tc(t)}"
        out.append(tuple(p))
    c["panels"] = out
    c["runtime"] = f"{round(t)} s"
    if kind == "sitcom":
        c["cost"] = (
            f"About ${round(t * 0.27 * 2.5 + 1.8)}: {round(t)} s of Seedance with native dialogue at $0.27 a second "
            f"is ${t * 0.27:.2f} per full pass; budgeted at 2.5 passes because the guides recommend 3 variations of every "
            "tricky shot; plus original theme (about $1), laugh and applause layers (about $0.50) and transcription QA (about $0.30). "
            "The 15 s cutdown reuses the same takes."
        )


def ul(items):
    return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def panels_table(c):
    rows = []
    for n, p in enumerate(c["panels"], 1):
        t, pic, line, delivery, text, sound = p[:6]
        who = p[6] if len(p) > 6 else c.get("voice_label", "Narrator")
        rows.append(
            f"<tr><td class='n'>{n}</td><td class='t'>{e(t)}</td><td>{e(pic)}</td>"
            f"<td><div class='who'>{e(who)}</div><div class='line'>{e(line)}</div>"
            f"<div class='del'>{e(delivery)}</div></td><td>{e(text)}</td><td>{e(sound)}</td></tr>"
        )
    return (
        "<div class='tbl'><table class='sb'><thead><tr><th>#</th><th>Time</th><th>Picture</th>"
        "<th>Line and delivery</th><th>On screen</th><th>Sound and music</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def card(c, cost):
    extra = ""
    if c.get("cast"):
        extra += f"<dt>Cast</dt><dd>{ul(c['cast'])}</dd>"
    if c.get("set"):
        extra += f"<dt>Set</dt><dd>{e(c['set'])}</dd>"
    return f"""
<article class="card" id="{e(c['id'])}">
  <header><span class="id">{e(c['id'])}</span><span class="tag">{e(c['style'])}</span>
  <span class="tag">{e(c['runtime'])}</span><span class="tag soft">{e(c['idea'])}</span></header>
  <h3>{e(c['title'])}</h3>
  <p class="log">{e(c['logline'])}</p>
  <div class="hook"><b>First 3 seconds.</b> {e(c['first3'])}</div>
  <dl>
    <dt>Visual style</dt><dd>{e(c['style_note'])}</dd>
    {extra}
    <dt>Product mechanic</dt><dd>{e(c['mechanic'])}</dd>
    <dt>Devices and why</dt><dd>{e(c['devices'])}</dd>
    <dt>Voice</dt><dd>{e(c['voice'])}</dd>
    <dt>Added sound</dt><dd>{e(c['sfx'])}</dd>
    <dt>Evidence</dt><dd>{e(c['evidence'])}</dd>
    <dt>Cost</dt><dd>{e(c.get('cost', cost))}</dd>
  </dl>
  <div class="flags"><b>Risk flags</b>{ul(c['risks'])}</div>
  <h4>Storyboard, 10 panels</h4>
  {panels_table(c)}
  <p class="approve">To approve: reply with <b>{e(c['id'])}</b> plus any changes. Contact sheets (keyframe images) start only after that.</p>
</article>"""


CSS = """
:root{--bg:#F7F8F6;--card:#fff;--ink:#0B1F17;--ink2:#56645D;--line:#DDE3DF;--acc:#0B996E;--soft:#E7F4EE;--warn:#9A4A06;--warnbg:#FDF1DF}
@media (prefers-color-scheme:dark){:root{--bg:#0E1512;--card:#16201B;--ink:#EEF4F0;--ink2:#A3B2AA;--line:#2A3731;--acc:#3FD39F;--soft:#1C2B24;--warn:#F2B865;--warnbg:#33260F}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 Inter,system-ui,sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding:32px 16px 80px}
h1{font-size:30px;margin:0 0 6px;letter-spacing:-.01em}.lede{color:var(--ink2);max-width:860px;margin:0 0 18px}
h2{font-size:25px;margin:44px 0 6px;padding-top:10px;border-top:2px solid var(--line)}
.box{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--acc);border-radius:10px;padding:14px 18px;margin:0 0 16px;max-width:1000px}
.box h3{margin:4px 0 6px;font-size:17px}.box ul,.box ol{margin:6px 0 0;padding-left:20px}.box li{margin:4px 0}
nav{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 8px}nav a{color:var(--acc);text-decoration:none;border:1px solid var(--line);padding:4px 10px;border-radius:999px;font-weight:600;font-size:13px;background:var(--card)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;margin:22px 0}
.card header{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.id{font-weight:700;color:var(--acc);margin-right:4px;font-size:17px}.tag{font-size:12px;padding:2px 9px;border-radius:999px;background:var(--soft);font-weight:600}.tag.soft{font-weight:500}
.card h3{font-size:24px;margin:8px 0 2px}.log{margin:0 0 14px;color:var(--ink2);max-width:900px}
.card h4{font-size:15px;margin:20px 0 6px}
.hook{background:var(--soft);border-radius:10px;padding:12px 14px;margin:0 0 14px}.hook b{color:var(--acc)}
dl{margin:0;display:grid;grid-template-columns:150px 1fr;gap:8px 14px;font-size:14px}dt{color:var(--ink2);font-weight:600}dd{margin:0;min-width:0}dd ul{margin:0;padding-left:18px}
.flags{margin-top:14px;background:var(--warnbg);color:var(--warn);border-radius:8px;padding:9px 12px;font-size:13.5px}.flags ul{margin:4px 0 0;padding-left:18px}
.tbl{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{text-align:left;vertical-align:top;border-top:1px solid var(--line);padding:8px 9px}th{color:var(--ink2);font-weight:600}
table.sb{min-width:980px}table.sb td.n{font-weight:700;color:var(--acc)}table.sb td.t{white-space:nowrap;font-variant-numeric:tabular-nums;color:var(--ink2)}
table.sb td:nth-child(3){width:30%}table.sb td:nth-child(4){width:30%}
.who{font-size:11.5px;font-weight:700;color:var(--acc);text-transform:uppercase;letter-spacing:.03em}.line{margin:2px 0}.del{font-size:12.5px;color:var(--ink2);font-style:italic}
.approve{font-size:13.5px;color:var(--ink2);margin:12px 0 0}
table.flow td:first-child{font-weight:700;white-space:nowrap;color:var(--acc)}
.small{font-size:13px;color:var(--ink2)}
"""


def flow_table():
    return "<div class='tbl'><table class='flow'>" + "".join(
        f"<tr><td>{i}. {e(a)}</td><td>{e(b)}</td></tr>" for i, (a, b) in enumerate(FLOW, 1)
    ) + "</table></div>"


def common_box(d, title):
    return f"<div class='box'><h3>{e(title)}</h3><ul>" + "".join(
        f"<li><b>{e(k.capitalize())}.</b> {e(v)}</li>" for k, v in d.items()
    ) + "</ul></div>"


def research_block(r):
    out = [f"<div class='box'><h3>{e(r['title'])}</h3>"]
    for h, items in r["sections"]:
        out.append(f"<p><b>{e(h)}</b></p>{ul(items)}")
    out.append("</div>")
    return "".join(out)


def build():
    for c in EXPLAINERS:
        retime(c, "explainer")
    for c in SITCOMS:
        retime(c, "sitcom")
    nav ="".join(f"<a href='#{c['id']}'>{c['id']} {e(c['title'])}</a>" for c in SITCOMS + EXPLAINERS)
    body = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ad Studio video concepts: sitcom and explainer</title>
<meta name="robots" content="noindex">
<style>{CSS}</style></head><body><div class="wrap">
<h1>Brevo Ad Studio: 10 video concepts with storyboards</h1>
<p class="lede">Five original 90s sitcom ads and five "one idea" explainers in the style of Deepstash's long-running Meta ads, each with a 10-panel storyboard. For review only: nothing has been generated or spent yet. Contact sheets come after you approve. Every product claim is from the approved Ad Studio launch copy.</p>
<nav>{nav}</nav>

<h2 id="research">What the research says</h2>
{research_block(DEEPSTASH)}
{research_block(SITCOM_RESEARCH)}

<h2 id="sitcom">Part A: 90s sitcom ads (S1 to S5)</h2>
{common_box(SITCOM_COMMON, "Applies to all five sitcoms")}
{''.join(card(c, COST_SITCOM) for c in SITCOMS)}

<h2 id="explainer">Part B: Deepstash-style explainers (E1 to E5)</h2>
<div class="box"><h3>The narration flow all five share</h3><p class="small">This is the Deepstash script skeleton, kept identical. Only the idea and the visual style change.</p>{flow_table()}</div>
{common_box(COMMON, "Applies to all five explainers")}
{''.join(card(c, COST_EXPLAINER) for c in EXPLAINERS)}

<h2>Next step</h2>
<div class="box"><ul>
<li>Reply with the concept ids you approve (for example S1, S5, E1, E4) and any changes.</li>
<li>For each approved concept I make the contact sheet: cast cards and keyframes for every panel, for your review before any video is generated.</li>
<li>Video generation only starts after you approve a contact sheet, with the cost restated.</li>
</ul></div>
<p class="small">Built 13 Dec 2026. Sources: Meta Ad Library (Deepstash page, 32 ads), ad transcripts, Instagram and TikTok comments, the sitcom research notes, Ad Studio launch_plan.json.</p>
</div></body></html>"""
    bad = [ch for ch in (chr(0x2014), chr(0x2013)) if ch in body]
    if bad:
        raise SystemExit(f"dash found: {bad}")
    text_only = re.sub(r"<style>.*?</style>", "", body, flags=re.S)
    text_only = re.sub(r"<[^>]+>", "", text_only)
    if "*" in text_only:
        raise SystemExit("asterisk found in text")
    (HERE / "index.html").write_text(body)
    print("ok", len(body))


if __name__ == "__main__":
    build()
