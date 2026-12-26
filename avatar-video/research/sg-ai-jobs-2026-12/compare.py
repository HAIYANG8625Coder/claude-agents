"""Compare AI Infra / Applied AI postings with traditional DevOps-SRE-platform and software-data postings:
pay, experience, competition, duties and tools mentioned in descriptions. Writes compare.json."""
import json, re, io, contextlib, statistics as st, datetime as dt
ns = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open("analyze.py").read(), ns)
TOOLS, AIW, I = ns["TOOLS"], ns["AIW"], re.I
TODAY = dt.date(2026, 12, 13)
ai = json.load(open("ai_jobs.json"))
G = {"AI Infra": [r for r in ai if r["bucket"] == "infra" and not r["intern"]],
     "Applied AI": [r for r in ai if r["bucket"] == "applied" and not r["intern"]]}
T, seen = json.load(open("trad_raw.json")), set()
G["Trad infra (DevOps/SRE/platform/cloud)"], G["Trad software/data"] = [], []
for r in T:
    t = r["title"]
    if AIW.search(t) or re.search(r"intern|trainee|gpu|mlops|llm", t, I): continue
    k = (t.lower(), r["company"])
    if k in seen or not r["min"] or not r["max"] or r["min"] < 500: continue
    if "Part Time" in r["emp"] and "Full Time" not in r["emp"]: continue
    seen.add(k); r["mid"] = (r["min"] + r["max"]) / 2; r["sal_ok"] = True
    r["age"] = max((TODAY - dt.date.fromisoformat(r["orig"] or r["posted"])).days, 1)
    if r["grp"] == "trad_infra" and re.search(r"devops|\bsre\b|site reliability|platform|cloud|infrastructure", t, I): G["Trad infra (DevOps/SRE/platform/cloud)"].append(r)
    elif r["grp"] == "trad_app" and re.search(r"software|backend|back-end|full ?stack|developer|data scientist|data engineer", t, I): G["Trad software/data"].append(r)
DUTY = {"Ship to production": r"\bproduction\b", "APIs / microservices": r"\bapis?\b|microservice", "Data pipelines / ETL": r"data pipeline|\betl\b|elt\b",
 "Uptime / incidents / on-call": r"uptime|availability|incident|on-call|on call", "Latency / throughput / performance": r"latency|throughput|performance (tuning|optimi)",
 "Cost optimisation": r"cost.(optimi|efficien|control|saving|reduc)", "Security / compliance": r"security|compliance",
 "GPU / compute clusters": r"\bgpus?\b|compute cluster|accelerator", "Model serving / inference": r"inference|model serving|serve models|serving",
 "Model monitoring / drift / versioning": r"model (monitoring|registry|versioning|lifecycle)|drift", "Training / fine-tuning models": r"fine.?tun|train(ing)? (models|llms|deep)",
 "LLM integration / prompts": r"\bllms?\b|large language|prompt", "Agents / RAG": r"\bagent(s|ic)?\b|\brag\b|retrieval.augmented",
 "Evaluation / benchmarks": r"evaluat|benchmark", "Guardrails / hallucination / responsible AI": r"guardrail|hallucinat|responsible ai|ai safety",
 "Prototype / PoC": r"prototyp|proof.of.concept|\bpoc\b", "Clients / stakeholders / use cases": r"stakeholder|client|use cases?|business (requirement|problem)"}
def q(v, p):
    v = sorted(v); i = (len(v) - 1) * p; lo = int(i); return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (i - lo)
def pct(g, rx): return round(100 * sum(1 for r in g if re.search(rx, r["desc"], I)) / len(g), 1)
OUT = {}
for name, g in G.items():
    m = [r["mid"] for r in g if r.get("sal_ok")]
    OUT[name] = {"n": len(g), "med": q(m, .5), "p25": q(m, .25), "p75": q(m, .75), "years_med": q([r["years"] for r in g if r["years"] is not None], .5),
                 "apps_med": q([r["apps"] for r in g if r["apps"] is not None], .5), "apps_wk": q([r["apps"] / r["age"] * 7 for r in g if r["apps"] is not None], .5),
                 "duty": {k: pct(g, rx) for k, rx in DUTY.items()}, "tools": {k: pct(g, rx) for k, rx in TOOLS.items()}}
json.dump(OUT, open("compare.json", "w"), ensure_ascii=False, indent=1)
names = list(OUT)
print("%-38s" % "", *("%14s" % n[:14] for n in names))
for f in ("n", "med", "p25", "p75", "years_med", "apps_med", "apps_wk"): print("%-38s" % f, *("%14.1f" % OUT[n][f] for n in names))
for sec in ("duty", "tools"):
    print("--", sec)
    for k in OUT[names[0]][sec]: print("%-38s" % k, *("%14.1f" % OUT[n][sec][k] for n in names))
