"""Render an AI with Saad tools post (1080x1350) from a JSON spec.

Usage: python3 make_post.py spec.json out_basename
Writes out_basename.png and out_basename.jpg (JPEG for Instagram).

Spec keys:
  title_top      e.g. "Turn Claude into a"
  title_main     e.g. "Video Editor"   (dark pill, big)
  subtitle_pre   e.g. "You need just"
  subtitle_pill  e.g. "15 free GitHub repos"
  items          list of {name, sub, stat, icon}; 6 to 15 items, 3 columns
                 icon is one of the keys in ICONS below
  cta_text       e.g. "and I'll send you all 15 repos"
  keyword        default "LINK"
Brand: deep teal #064653, cream #FCE9C9, beige #F5DDB8, orange #F28C28, Poppins.
"""
import html, json, sys
from playwright.sync_api import sync_playwright
from PIL import Image

E = html.escape
ICONS = {
 "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
 "wave": '<path d="M4 10v4M8 7v10M12 4v16M16 7v10M20 10v4"/>',
 "clapper": '<path d="M4 10h16v10H4zM4 10l2-5 14 2-1 3M9 5.6l2 3.6M14 6.4l2 3.4"/>',
 "scissors": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.5 7.5 20 19M8.5 16.5 20 5"/>',
 "play": '<path d="M9 4l7 5-7 5zM3 19h18"/><circle cx="12" cy="19" r="2"/>',
 "phone": '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M10.5 9.5l4 2.5-4 2.5z"/>',
 "user": '<circle cx="10" cy="8" r="4"/><path d="M3 21c0-4 3-7 7-7s7 3 7 7M17 3h4v4h-4z"/>',
 "film": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9h18M3 15h18M7 5v4M12 5v4M17 5v4M7 15v4M12 15v4M17 15v4"/>',
 "sliders": '<path d="M4 7h16M4 12h16M4 17h16"/><circle cx="9" cy="7" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="8" cy="17" r="2"/>',
 "curve": '<circle cx="5" cy="19" r="2"/><circle cx="19" cy="5" r="2"/><path d="M6.5 17.5C9 12 15 12 17.5 6.5"/>',
 "layers": '<path d="M12 3 3 8l9 5 9-5zM3 12.5l9 5 9-5M3 17l9 5 9-5"/>',
 "cube": '<path d="M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5M12 12v10"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 "run": '<circle cx="14" cy="4" r="2"/><path d="M8 21l3-6 3 2v4M6 12l3-4h5l3 4M11 8l-1 7"/>',
 "list": '<path d="M4 6l1.5 1.5L8 5M4 12l1.5 1.5L8 11M4 18l1.5 1.5L8 17M11 6h9M11 12h9M11 18h9"/>',
 "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
 "image": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 17l-5-5-9 8"/>',
 "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
 "chat": '<path d="M4 4h16v12H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
 "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
 "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
 "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 "doc": '<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>',
 "spark": '<path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6 5.6 18.4"/>',
}

CSS = """
body{margin:0;font-family:'Poppins',sans-serif}
.card{position:relative;background:#FFFBF3;border:2px solid #F5DDB8;border-radius:22px;padding:18px 20px;display:flex;flex-direction:column;gap:6px;box-shadow:0 6px 0 #F5DDB8;min-width:0}
.top{display:flex;align-items:center;gap:10px}
.num{background:#064653;color:#FCE9C9;font-weight:800;font-size:19px;border-radius:10px;padding:2px 9px;line-height:1.4}
.name{font-weight:700;font-size:24px;color:#064653;line-height:1.15;letter-spacing:-0.3px}
.repo{font-size:15.5px;font-weight:500;color:#3d5f66;line-height:1.3;padding-right:66px;word-break:break-word}
.star{font-size:18px;font-weight:700;color:#F28C28;padding-right:66px}
.star b{color:#064653;font-weight:800}
.tile{position:absolute;right:16px;bottom:16px;width:56px;height:56px;border-radius:16px;background:#FCE9C9;display:flex;align-items:center;justify-content:center}
.tile svg{width:30px;height:30px;stroke:#064653;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
"""

def render(spec, out):
    items = spec["items"]
    cards = []
    for i, it in enumerate(items):
        stat = f'<div class="star">★ <b>{E(it["stat"])}</b></div>' if it.get("stat") else ""
        cards.append(f'''<div class="card"><div class="top"><span class="num">{i+1:02d}</span><span class="name">{E(it["name"])}</span></div>
<div class="repo">{E(it.get("sub",""))}</div>{stat}<div class="tile"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS.get(it.get("icon"), ICONS["spark"])}</svg></div></div>''')
    kw = E(spec.get("keyword", "LINK"))
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div style="width:1080px;height:1350px;box-sizing:border-box;background:#FCE9C9;position:relative;overflow:hidden;padding:0 40px 36px;display:flex;flex-direction:column;align-items:center">
<div style="position:absolute;right:-120px;top:-120px;width:360px;height:360px;border-radius:50%;background:#F5DDB8"></div>
<div style="position:absolute;left:-90px;top:300px;width:200px;height:200px;border-radius:50%;border:26px solid #F5DDB8"></div>
<div style="position:relative;background:#064653;color:#FCE9C9;font-weight:800;font-size:40px;padding:12px 56px 16px;border-radius:0 0 34px 34px;letter-spacing:-0.5px"><span style="color:#F28C28">AI</span> with Saad</div>
<h1 style="position:relative;margin:26px 0 0;font-size:72px;font-weight:800;color:#064653;line-height:1.05;letter-spacing:-2px;text-align:center;display:flex;align-items:center;gap:16px">
<span style="display:inline-flex;width:74px;height:74px;border-radius:20px;background:#F28C28;align-items:center;justify-content:center;flex:none"><svg viewBox="0 0 24 24" style="width:48px;height:48px;stroke:#FCE9C9;stroke-width:2.6;stroke-linecap:round;fill:none">{ICONS["spark"]}</svg></span>{E(spec["title_top"])}</h1>
<div style="position:relative;margin-top:14px;background:#064653;color:#FCE9C9;font-size:88px;font-weight:800;line-height:1;padding:12px 44px 22px;border-radius:28px;letter-spacing:-2.5px;box-shadow:0 8px 0 #F28C28;text-align:center">{E(spec["title_main"])}</div>
<div style="position:relative;margin:30px 0 26px;display:flex;align-items:center;gap:18px;font-size:34px;font-weight:600;color:#064653">
<span style="width:60px;height:3px;background:#064653"></span>{E(spec["subtitle_pre"])} <span style="background:#F28C28;color:#064653;font-weight:800;padding:2px 22px 4px;border-radius:16px">{E(spec["subtitle_pill"])}</span><span style="width:60px;height:3px;background:#064653"></span></div>
<div style="position:relative;width:100%;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;flex:1;align-content:stretch">{''.join(cards)}</div>
<div style="position:relative;margin-top:24px;width:100%;box-sizing:border-box;background:#064653;border-radius:28px;padding:18px 28px;display:flex;align-items:center;gap:18px;color:#FCE9C9;font-size:30px;font-weight:600">
<svg viewBox="0 0 24 24" style="width:44px;height:44px;flex:none;stroke:#F28C28;fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round">{ICONS["chat"]}</svg>
<span>Comment</span><span style="background:#F28C28;color:#064653;font-weight:800;padding:2px 20px 4px;border-radius:14px">{kw}</span><span style="flex:1">{E(spec["cta_text"])}</span></div>
</div></body></html>"""
    open(out + ".html", "w").write(doc)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + out + ".html"); pg.wait_for_timeout(800)
        overflow = pg.evaluate("document.body.scrollHeight > 1352 || [...document.querySelectorAll('.card')].some(c => c.scrollHeight > c.clientHeight + 2)")
        pg.screenshot(path=out + ".png")
        b.close()
    Image.open(out + ".png").convert("RGB").save(out + ".jpg", quality=88, optimize=True)
    print("rendered", out, "OVERFLOW!" if overflow else "fits")

if __name__ == "__main__":
    import os
    render(json.load(open(sys.argv[1])), os.path.abspath(sys.argv[2]))
