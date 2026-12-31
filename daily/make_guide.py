"""Render an AI with Saad free-guide PDF (720x1000 pages) from a JSON spec.

Usage: python3 make_guide.py spec.json out.pdf

Spec keys:
  title        PDF title
  tag          cover badge, e.g. "FREE GUIDE"
  cover_title  cover headline; wrap the accent words in *stars* to colour them orange
  cover_lines  list of 1-3 short lines under the headline
  pages        list of {heading, cards:[{n, title, body: str|list, link?}], code?, note?}
               keep 3-5 cards per page; code is an optional copy-paste block shown before the cards
The last page should end with a note asking readers to follow AI with Saad.
"""
import html, json, re, sys, os
from playwright.sync_api import sync_playwright

E = html.escape
CSS = """
@page { size: 720px 1000px; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; font-family: 'Poppins', sans-serif; color: #064653; }
.page { width: 720px; height: 1000px; padding: 48px 52px; page-break-after: always; position: relative; overflow: hidden; background: #FCE9C9 }
.page:last-child { page-break-after: auto }
.cover { background: #064653; color: #FCE9C9; display: flex; flex-direction: column; justify-content: center }
.brand { position: absolute; top: 40px; left: 52px; background: #FCE9C9; color: #064653; font-weight: 800; font-size: 18px; padding: 6px 16px; border-radius: 12px }
.brand b { color: #F28C28 }
.tag { display: inline-block; background: #F28C28; color: #064653; font-weight: 800; font-size: 20px; padding: 6px 18px; border-radius: 12px; margin-bottom: 22px; align-self: flex-start }
.cover h1 { font-size: 62px; line-height: 1.05; margin: 0 0 22px; font-weight: 800; letter-spacing: -1.5px }
.cover h1 span { color: #F28C28 }
.cover p { font-size: 23px; line-height: 1.45; margin: 0 0 14px; font-weight: 500 }
.foot { position: absolute; bottom: 34px; left: 52px; right: 52px; font-size: 16px; font-weight: 600; display: flex; justify-content: space-between; opacity: .9 }
h2 { font-size: 34px; margin: 0 0 20px; font-weight: 800; letter-spacing: -.5px }
.card { background: #FFFBF3; border: 2px solid #F5DDB8; border-radius: 18px; padding: 16px 20px; margin-bottom: 14px; box-shadow: 0 5px 0 #F5DDB8 }
.card h3 { margin: 0 0 6px; font-size: 22px; font-weight: 700; display: flex; gap: 10px; align-items: center }
.num { background: #064653; color: #FCE9C9; font-size: 16px; font-weight: 800; border-radius: 8px; padding: 1px 9px }
.card p { margin: 0; font-size: 17px; line-height: 1.45; color: #2c4f56 }
.link { font-size: 15px; font-weight: 600; color: #b45f12; word-break: break-all; margin-top: 4px !important }
.code { background: #064653; color: #FCE9C9; font-family: 'DejaVu Sans Mono', monospace; font-size: 14.5px; line-height: 1.55; border-radius: 14px; padding: 16px 18px; white-space: pre-wrap; margin: 8px 0 14px }
.note { background: #F28C28; color: #064653; font-weight: 600; border-radius: 16px; padding: 14px 18px; font-size: 17px; line-height: 1.45; margin-top: 6px }
.pnum { position: absolute; bottom: 24px; right: 52px; font-size: 14px; font-weight: 700; opacity: .6 }
"""

def build(spec, out):
    t = E(spec["cover_title"])
    t = re.sub(r"\*(.+?)\*", r"<span>\1</span>", t)
    pages = [f'''<div class="page cover"><div class="brand"><b>AI</b> with Saad</div><div class="tag">{E(spec.get("tag","FREE GUIDE"))}</div>
<h1>{t}</h1>{''.join(f"<p>{E(l)}</p>" for l in spec.get("cover_lines", []))}
<div class="foot"><span>Instagram @ai_with_saad</span><span>Facebook: Ai with Saad</span></div></div>''']
    n = len(spec["pages"]) + 1
    for i, pg in enumerate(spec["pages"]):
        inner = f'<h2>{E(pg["heading"])}</h2>'
        if pg.get("code"):
            inner += f'<div class="code">{E(pg["code"])}</div>'
        for c in pg.get("cards", []):
            body = c.get("body", "")
            body = [body] if isinstance(body, str) else body
            link = f'<p class="link">{E(c["link"])}</p>' if c.get("link") else ""
            inner += f'<div class="card"><h3><span class="num">{E(str(c.get("n","✓")))}</span>{E(c["title"])}</h3>{"".join(f"<p>{E(b)}</p>" for b in body)}{link}</div>'
        if pg.get("note"):
            inner += f'<div class="note">{E(pg["note"])}</div>'
        pages.append(f'<div class="page">{inner}<div class="pnum">{i+2}/{n}</div></div>')
    doc = f"<!doctype html><html><head><meta charset='utf-8'><title>{E(spec['title'])}</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
    hp = os.path.splitext(out)[0] + ".html"
    open(hp, "w").write(doc)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page()
        pg.goto("file://" + hp); pg.wait_for_timeout(400)
        over = pg.evaluate("[...document.querySelectorAll('.page')].some(p => p.scrollHeight > p.clientHeight + 2)")
        pg.pdf(path=out, width="720px", height="1000px", print_background=True)
        b.close()
    print("built", out, "OVERFLOW!" if over else "fits")

if __name__ == "__main__":
    build(json.load(open(sys.argv[1])), os.path.abspath(sys.argv[2]))
