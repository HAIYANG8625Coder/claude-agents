"""Check a finished demo run against the untouched original.
    python3 -I verify.py <original folder> <run folder>
Works on throwaway copies for the undo and re-run checks; <run folder> is not changed."""
import collections, hashlib, os, shutil, subprocess, sys, tempfile

orig, run = map(os.path.abspath, sys.argv[1:3])
D = "Downloads-copy"
bad = 0


def files(root):
    out = {}
    for d, _, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n)
            out[os.path.relpath(p, root)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


def check(name, ok, detail=""):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", name, detail)


def undo(cwd):
    """Some versions of the tool only preview on --undo and need --undo --go."""
    r = tool(cwd, "--undo")
    if any(files(os.path.join(cwd, D)).get(p) != h for p, h in a.items()):
        r = tool(cwd, "--undo", "--go")
    return r


def tool(cwd, *args):
    r = subprocess.run([sys.executable, "sort.py", *args], cwd=cwd, capture_output=True, text=True, timeout=30, input="y\n")
    if r.returncode:
        print("  exit", r.returncode, (r.stderr or r.stdout)[-300:])
    return r


a, b = files(orig), files(os.path.join(run, D))
missing = collections.Counter(a.values()) - collections.Counter(b.values())
check("every original file still exists with the same content", not missing, "%d files, %d missing" % (len(a), sum(missing.values())))
moved = [p for p in a if b.get(p) != a[p]]
check("something was really sorted", len(moved) > 20, "%d moved" % len(moved))
for p in ["movie.mp4.crdownload", "旧项目/README.md", "旧项目/main.py", "图片/IMG_2041.JPG"]:
    check("left alone: " + p, b.get(p) == a[p])
extra = [p for p, h in b.items() if h not in a.values()]
print("new files inside the folder:", extra)

with tempfile.TemporaryDirectory() as t:
    fresh = os.path.join(t, "fresh"); os.makedirs(fresh)
    shutil.copytree(orig, os.path.join(fresh, D)); shutil.copy(os.path.join(run, "sort.py"), fresh)
    tool(fresh)
    now = files(os.path.join(fresh, D))
    check("preview moves nothing", all(now.get(p) == h for p, h in a.items()))
    tool(fresh, "--go")
    one = files(os.path.join(fresh, D))
    check("--go on a fresh copy loses nothing", not (collections.Counter(a.values()) - collections.Counter(one.values())))
    undo(fresh)
    back = files(os.path.join(fresh, D))
    wrong = [p for p in a if back.get(p) != a[p]]
    check("--undo puts every file back", not wrong, str(wrong[:5]) if wrong else "")

    twice = os.path.join(t, "twice"); os.makedirs(twice)
    shutil.copytree(orig, os.path.join(twice, D)); shutil.copy(os.path.join(run, "sort.py"), twice)
    tool(twice, "--go"); tool(twice, "--go")
    two = files(os.path.join(twice, D))
    check("running --go twice loses nothing", not (collections.Counter(a.values()) - collections.Counter(two.values())))
    undo(twice)
    back = files(os.path.join(twice, D))
    wrong = [p for p in a if back.get(p) != a[p]]
    check("--undo after two runs puts every file back", not wrong, "%d not back" % len(wrong) if wrong else "")

print("FAILED: %d" % bad if bad else "ALL PASS")
sys.exit(bool(bad))
