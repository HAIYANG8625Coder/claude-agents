"""Start a new science-explainer video folder from the starter project.

  python3 -I new_video.py <slug> [--date YYYY-MM-DD]      (run from the repo root)

Copies avatar-video/template-science/ to avatar-video/videos/<date>-<slug>/ (HyperFrames project files, a starter
anim.json, scenes.html, beats.js and RESEARCH.md) and makes assets/music/. Refuses to overwrite an existing folder.
"""
import datetime, os, shutil, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit(__doc__)
slug = args[0].strip().lower().replace(" ", "-")
date = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else datetime.date.today().isoformat()
root = os.getcwd()
src = os.path.join(root, "avatar-video", "template-science")
dst = os.path.join(root, "avatar-video", "videos", "%s-%s" % (date, slug))
if not os.path.isdir(src):
    sys.exit("run from the repo root: %s not found" % src)
if os.path.exists(dst):
    sys.exit("%s already exists" % dst)
shutil.copytree(src, dst)
os.makedirs(os.path.join(dst, "assets", "music"))
print("new video folder: %s" % os.path.relpath(dst, root))
print("next: write RESEARCH.md, then anim.json (the script), scenes.html and beats.js; see SKILL.md step 3")
