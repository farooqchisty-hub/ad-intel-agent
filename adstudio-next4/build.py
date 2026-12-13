"""Review page for the next four Ad Studio films: screenplays with a composed frame per shot, cast, units, cost and the contact sheets.
python3 build.py -> index.html (+ img/). Source of truth: ad-intel/video/work/adstudio-ads/next4/screenplays.py. No em or en dashes, no asterisks."""
import html, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
WORK = Path("/Users/farooq.chisty/claude fc/ad-intel/video/work/adstudio-ads/next4")
sys.path.insert(0, str(WORK))
import screenplays as SP  # noqa: E402

e = html.escape
IMG = HERE / "img"; IMG.mkdir(exist_ok=True)

def sips(src, dst, w):
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["sips", "-Z", str(w), "-s", "format", "jpeg", "-s", "formatOptions", "80", str(src), "--out", str(dst)], check=True, capture_output=True)

def tc(t): return f"{int(t // 60)}:{t % 60:04.1f}"

def frames_for(film, i):
    out = []
    for suf in ["", "a", "b", "c"]:
        f = WORK / "frames" / f"{film['slug']}_{i + 1:02d}{suf}.jpg"
        if f.exists():
            d = IMG / f.name; sips(f, d, 960); out.append(d.name)
    return out

def say(t): return e(t.replace("Brev-oh", "Brevo"))

def film_html(film):
    sheet = WORK / "sheets" / f"{film['id']}_{film['slug']}_contact_sheet.jpg"
    sheet_small = IMG / sheet.name; sips(sheet, sheet_small, 1800)
    h = [f'<section id="{film["slug"]}"><h2>{e(film["title"])} <span class="rt">{e(film["runtime"])}</span></h2>']
    if film["kind"] == "sitcom":
        h.append(f'<p class="meta">90s sitcom · {e(film["episode"])} · {e(film["id"])} in the concepts list</p>')
    else:
        h.append(f'<p class="meta">Explainer · {e(film["style"])} · {e(film["id"])} in the concepts list</p>')
        h.append(f'<p class="hook"><span>Hook strip</span> {e(film["hook"])}</p>')
    h.append(f'<p class="logline">{e(film["logline"])}</p>')
    h.append(f'<p class="prod">Product in the story: {e(film["product"])}</p>')
    h.append('<h3>Why it works</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in film["why"]) + "</ul>")
    if film["kind"] == "sitcom":
        h.append('<h3>Cast</h3><div class="cast">')
        for cid, name, desc, voice in film["cast"]:
            if cid == "gary":
                img = '<div class="voiceonly">voice only<br>(speakerphone)</div>'
            else:
                src = WORK / "kf" / f"card_{cid}.jpg"; d = IMG / f"{film['slug']}_card_{cid}.jpg"; sips(src, d, 600); img = f'<img src="img/{d.name}" alt="{e(name)}">'
            h.append(f'<figure>{img}<figcaption><b>{e(name)}</b><br>{e(desc)}<br><i>{e(voice)}</i></figcaption></figure>')
        h.append("</div>")
        h.append(f'<p class="set">Set: {e(film["set"])}</p>')
    else:
        h.append(f'<p class="set">Voice: {e(film["voice"])}</p>')
        h.append('<h3>Narration</h3><div class="vo">' + "".join(f'<p><span>{tc(a)}</span> {say(t)}</p>' for a, b, t in film["vo"]) + "</div>")
    h.append('<h3>Screenplay, shot by shot</h3><div class="shots">')
    for i, sh in enumerate(film["shots"]):
        imgs = "".join(f'<a href="img/{n}"><img src="img/{n}" loading="lazy" alt="shot {i + 1}"></a>' for n in frames_for(film, i))
        lines = "".join(f'<p class="line"><b>{e(w)}:</b> {say(l)}' + (f' <i>({e(d)})</i>' if d else "") + "</p>" for w, l, d in sh.get("lines", []))
        extra = ""
        if sh.get("text"): extra += f'<p class="ost">On screen: {e(sh["text"])}</p>'
        if sh.get("sound"): extra += f'<p class="snd">Sound: {e(sh["sound"])}</p>'
        h.append(f'<div class="shot"><div class="imgs">{imgs}</div><div class="txt"><p class="tc"><b>{i + 1}</b> {tc(sh["tc"][0])} to {tc(sh["tc"][1])} <span>{e(sh["unit"])}</span></p>'
                 f'<p class="pic">{e(sh["pic"])}</p>{lines}{extra}</div></div>')
    h.append("</div>")
    if film.get("units"):
        h.append('<h3>Generation units</h3><table class="units"><tr><th>Unit</th><th>What</th><th>How</th><th>Length</th></tr>' +
                 "".join(f"<tr><td>{e(u)}</td><td>{e(w)}</td><td>{e(hw)}</td><td>{f'{s:.1f} s' if s else ''}</td></tr>" for u, w, hw, s in film["units"]) + "</table>")
    h.append('<h3>Risks and checks</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in film["risks"]) + "</ul>")
    h.append(f'<p class="cost">Cost: {e(film["cost"])}</p>')
    h.append(f'<p class="dl"><a href="img/{sheet_small.name}">Open the full contact sheet (one image)</a></p></section>')
    return "\n".join(h)

CSS = """
body{font:16px/1.55 -apple-system,Inter,Segoe UI,sans-serif;color:#1d1d22;background:#faf9f6;margin:0}
main{max-width:1180px;margin:0 auto;padding:36px 22px 80px}
h1{font-size:34px;line-height:1.2;margin:0 0 8px}h2{font-size:30px;margin:64px 0 6px;padding-top:24px;border-top:3px solid #1d1d22}
h2 .rt{font-size:18px;color:#0b996e;font-weight:600;margin-left:8px}h3{font-size:19px;margin:30px 0 10px}
.lead{font-size:18px;color:#333}.meta{color:#666;margin:0 0 10px}.logline{font-size:18px}.prod{color:#0b996e;font-weight:600}
.hook{display:inline-block;background:#000;color:#fff;padding:10px 16px;font-weight:700;border-radius:4px}.hook span{opacity:.6;font-weight:500;margin-right:8px}
nav a{display:inline-block;margin:4px 10px 4px 0;padding:6px 12px;background:#fff;border:1px solid #ddd;border-radius:20px;color:#1d1d22;text-decoration:none}
.box{background:#fff;border:1px solid #e3e1da;border-radius:12px;padding:16px 22px;margin:20px 0}
.cast{display:flex;gap:16px;flex-wrap:wrap}.cast figure{margin:0;width:200px}.cast img{width:200px;height:266px;object-fit:cover;border-radius:8px}
.voiceonly{width:200px;height:266px;border-radius:8px;background:#e8e6e0;display:flex;align-items:center;justify-content:center;text-align:center;color:#666}
.cast figcaption{font-size:13px;color:#555;margin-top:6px}.set{color:#555;font-size:15px}
.vo p{margin:4px 0}.vo span{display:inline-block;width:52px;color:#999;font-variant-numeric:tabular-nums}
.shot{display:flex;gap:18px;padding:16px 0;border-bottom:1px solid #e6e4de}.imgs{display:flex;gap:8px;flex:0 0 auto}
.imgs img{width:170px;height:302px;object-fit:cover;border-radius:6px;border:1px solid #ddd}
.txt{flex:1}.tc{margin:0 0 6px;font-variant-numeric:tabular-nums}.tc span{color:#999;margin-left:8px;font-size:14px}.pic{color:#555;margin:0 0 8px}
.line{margin:3px 0}.line i{color:#888}.ost{color:#0b996e;font-size:14px;margin:6px 0 0}.snd{color:#b86e28;font-size:14px;margin:2px 0 0}
table.units{border-collapse:collapse;width:100%;font-size:14px}.units td,.units th{border-bottom:1px solid #e3e1da;padding:6px 8px;text-align:left;vertical-align:top}
.cost{font-weight:600}.dl a{color:#0b996e;font-weight:600}
@media(max-width:760px){.shot{flex-direction:column}.imgs img{width:150px;height:267px}}
"""

def page():
    films = SP.ALL
    nav = "".join(f'<a href="#{f["slug"]}">{e(f["title"])} ({e(f["runtime"])})</a>' for f in films)
    intro = f"""
<h1>Ad Studio: the next four films, for review</h1>
<p class="lead">Four screenplays of about 60 s each, with a composed frame for every shot: two 90s sitcoms and two explainers. Only keyframes have been made so far ($3.72). Nothing goes to video until you approve, change or cut each one.</p>
<div class="box"><h3 style="margin-top:0">What changed from your notes</h3><ul>
<li>Length: every film is 61 to 63 s.</li>
<li>Sitcom jokes come from the characters now, with a setup, a punchline and a callback at the end. The product never gets pitched in the scene: it enters through the plot, and each product step lands as a punchline.</li>
<li>Product scope: finding winners in Ad Radar, cloning, making statics and UGC creator videos, and launching on Meta. Nothing about approvals or auto-optimisation.</li>
<li>Wording: always UGC creator, never AI avatar.</li>
<li>Explainers: no Brevo logo at the top. A plain black strip with the hook line in white, like an organic post. The brand only appears at the end card.</li>
<li>The real UI sits inside each film's world: the 90s laptop and TV in the sitcoms, an engraved frame and a felt frame in the explainers. Each Connect Meta screen has its marker on the button.</li>
<li>Picks: S5 and S2 for the sitcoms, E1 and E3 for the explainers. I skipped S4 (Nobody Asks Marcy) because its whole joke is about approving things.</li>
</ul></div>
<div class="box"><b>Production estimate for all four:</b> about $45 for one pass, with a budget of about $82 including re-rolls. Every take goes through the usual checks: two transcribers on every brand word, a frame scan, about -14 LUFS and under 30 MB.</div>
<nav>{nav}</nav>"""
    body = intro + "\n".join(film_html(f) for f in films)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ad Studio: next four films for review</title><meta name="robots" content="noindex"><style>{CSS}</style></head><body><main>{body}</main></body></html>"""
    bad = [c for c in ("—", "–", "*") if c in doc]
    assert not bad, f"house rule broken: {bad}"
    (HERE / "index.html").write_text(doc)
    print("wrote", HERE / "index.html", len(doc))

if __name__ == "__main__":
    page()
