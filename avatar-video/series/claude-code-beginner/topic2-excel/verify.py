"""Check one recorded run against the known right answers.   python3 verify.py runs/run1"""
import csv, json, os, re, sys
R = sys.argv[1]; T = json.load(open(R + "/truth.json")); ok = True
def show(name, good, info=""):
    global ok; ok &= bool(good); print("PASS" if good else "FAIL", name, info)
def table(turn):
    raw = open(f"{R}/after-turn{turn}/汇总.csv", "rb").read(); rows = list(csv.reader(raw.decode("utf-8-sig").splitlines())); d = {}
    for r in rows:
        k = next((s for s in list(T["stores"]) + ["总计", "合计"] if r and s in r[0]), None)
        if k: d["总计" if k == "合计" else k] = [float(x.replace(",", "").replace("¥", "")) for x in r[1:] if re.fullmatch(r"¥?-?[\d,]+(\.\d+)?", x.strip())]
    return raw, d
text = lambda t: re.sub(r"[,\s]", "", re.sub(r"<(style|script).*?</\1>", "", open(f"{R}/after-turn{t}/报告.html").read(), flags=re.S))
show("original tables unchanged", open(R + "/original-hashes.txt").read() == open(R + "/hashes-after.txt").read())
E = 102     # three orders with an empty amount: both "filled in and said so" and "left out until confirmed" follow the rules
LAST = 5 if os.path.isdir(R + "/after-turn5") else 4
raw, d2 = table(2); _, d4 = table(LAST)
show("汇总.csv opens in Excel without broken Chinese (BOM)", raw[:3] == b"\xef\xbb\xbf")
left = T["total"] - E in d4.get("总计", []); T["total"] -= E * left; T["stores"]["高新区店"] -= E * left; print("INFO empty amounts:", "left out until confirmed" if left else "filled in as quantity x price")
for s, v in T["stores"].items(): show(f"after the fix, {s} = {v}", v in d4.get(s, []), d4.get(s))
show(f"after the fix, total = {T['total']}", T["total"] in d4.get("总计", []), d4.get("总计"))
print("INFO before the fix:", {k: v for k, v in d2.items()}, "| expected with 500 cups:", T["total_before_fix"], "| or with the order left out:", T["total"] - 110)
show("doubtful order is listed for a person", T["wrong_quantity"] in text(2) or "500" in text(2))
show("problems to confirm are still listed", all(x in text(LAST) for x in T["empty_amounts"]))
show("report shows the right total", str(T["total"]) in text(LAST)); show("report names the correction", re.search("500.{0,60}5", text(LAST)))
for t in (2, LAST):
    h = open(f"{R}/after-turn{t}/报告.html").read(); show(f"turn {t} report uses nothing from the internet", not re.search(r"(src|href)=[\"']https?://|@import|url\(https?:", h))
for i in range(1, LAST + 1):
    e = [json.loads(l) for l in open(f"{R}/turn{i}.jsonl") if l.strip()]; r = next(x for x in reversed(e) if x.get("type") == "result")
    print(f"turn {i}: {r['duration_ms'] / 1000:.0f} s, US${r['total_cost_usd']:.2f}, {'error' if r.get('is_error') else 'ok'}, refused commands: {len(r.get('permission_denials', []))}\n   ", r.get("result", "")[:1500].replace("\n", "\n    "))
print("ALL PASS" if ok else "SOMETHING FAILED")
