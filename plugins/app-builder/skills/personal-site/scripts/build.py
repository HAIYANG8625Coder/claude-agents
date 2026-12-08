#!/usr/bin/env python3
"""Build a personal site from one source page.

  build.py SRC.html IMG_DIR SITE.json artifact OUT.html   one file, images inlined (for an Artifact)
  build.py SRC.html IMG_DIR SITE.json pages    OUT_DIR    index.html + img/ (for GitHub Pages)

SRC.html is written the way an Artifact page is written (no <html>/<head>/<body>, <title> and <style> first).
Images are referenced as IMG_<name> (file IMG_DIR/<name>.jpg). The video list in SITE.json replaces
SITE.json["videos_placeholder"]; YouTube thumbnails are IMG_DIR/<video id>.jpg.
"""
import base64, json, pathlib, re, shutil, sys

src_p, img_p, site_p, mode, out_p = sys.argv[1:6]
src = pathlib.Path(src_p).read_text()
img = pathlib.Path(img_p)
site = json.loads(pathlib.Path(site_p).read_text())
out = pathlib.Path(out_p)

def ref(name):
    if mode == "artifact":
        return "data:image/jpeg;base64," + base64.b64encode((img / f"{name}.jpg").read_bytes()).decode()
    return f"img/{name}.jpg"

play = '<span class="play"><i><svg viewBox="0 0 24 24"><path d="M6 4l15 8-15 8z"/></svg></i></span>'
vids = "".join(
    f'<a class="vid" href="https://youtu.be/{v["id"]}" target="_blank" rel="noopener"><span class="thumb">'
    f'<img src="IMG_{v["id"]}" alt="" loading="lazy">{play}<span class="ep">{v["label"]}</span></span>'
    f'<span class="cap">{v["title"]}<small>{v["sub"]}</small></span></a>'
    for v in site.get("videos", []))
if site.get("videos_placeholder"):
    src = src.replace(site["videos_placeholder"], site["videos_open"] + vids + "</div>")
used = sorted(set(re.findall(r"IMG_([\w-]+)", src)))
body = re.sub(r"IMG_([\w-]+)", lambda m: ref(m.group(1)), src)

if mode == "artifact":
    out.write_text(body)
else:
    body = body.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    d = site["description"]
    head = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{d}">
<meta property="og:title" content="{site['title']}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{site['url']}{site['og_image']}">
<meta property="og:url" content="{site['url']}">
<meta name="twitter:card" content="summary">
<meta name="twitter:creator" content="{site.get('x_handle', '')}">
<link rel="icon" href="{site['og_image']}">
<style>:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}body{{margin:0}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
'''
    i = body.index("</style>") + len("</style>")
    out.mkdir(parents=True, exist_ok=True)
    (out / "img").mkdir(exist_ok=True)
    for n in used:
        shutil.copy(img / f"{n}.jpg", out / "img" / f"{n}.jpg")
    (out / "index.html").write_text(head + body[:i] + "\n</head>\n<body>\n" + body[i:] + "\n</body>\n</html>\n")
    (out / ".nojekyll").touch()
print(mode, "ok:", len(used), "images", "->", out)
