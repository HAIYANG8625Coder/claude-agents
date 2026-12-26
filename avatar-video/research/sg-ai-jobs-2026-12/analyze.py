"""Classify MCF AI postings into Infra / Applied / Research / Governance / Non-tech and compute stats on every dimension.
Reads raw.json, writes ai_jobs.json (kept postings) and stats.json, prints a readable dump."""
import json, re, statistics as st, datetime as dt
from collections import Counter, defaultdict
TODAY = dt.date(2026, 12, 13)
J = json.load(open("raw.json"))
I = re.I
AIW = re.compile(r"\b(ai|a\.i\.|artificial intelligence|machine learning|ml|mlops|llmops|llms?|gen ?ai|generative|deep learning|computer vision|nlp|natural language|agentic|rag|genai|large language)\b", I)
INFRA_T = re.compile(r"mlops|llmops|ml ?ops|\b(gpu|cuda|hpc|npu|asic|sre)\b|high.performance comput|data cent(er|re)|inference|serving|ai accelerator|silicon|\bchip|hardware|(ai|ml|data|machine learning) platform|platform engineer|infra|devops|site reliability|cloud|kubernetes|data engineer|vector|security|network|systems? engineer|storage", I)
def ai_relevant(j):
    t = j["title"]
    if re.search(r"healthcare|nurse|cleaning|home care|caregiver", t, I): return False
    if AIW.search(t): return True
    if re.search(r"\b(gpu|cuda|hpc|npu)\b|inference|mlops|llmops|high.performance comput", t, I): return True
    if re.search(r"data cent(er|re)", t, I) and re.search(r"\bgpu|ai (workload|infrastructure|cluster)|liquid cool", j["desc"], I): return True
    return False
def bucket(t):
    if re.search(r"governance|\brisk\b|compliance|responsible ai|ai ethic|assurance|audit|policy|regulat", t, I): return "gov"
    if re.search(r"marketing|sales|business development|\bbd\b|recruit|account (manager|executive)|video|content|designer|\bfunds?\b|capital raising|investor|procurement|\bgtm\b|go-to-market|legal|finance manager|trainer|annotat|tutor|teacher|lecturer|writer|customer|operations executive|admin", t, I): return "nontech"
    if re.search(r"research|scientist(?<!data scientist)|\bresearcher\b|post-?doc", t, I) and not re.search(r"applied scientist|data scientist", t, I): return "research"
    if re.search(r"forward deployed|application engineer|applied ai|solutions? (engineer|architect|consultant)|strategist", t, I) and not re.search(r"\binfra|gpu|hpc|data cent|security", t, I): return "applied"
    if INFRA_T.search(t): return "infra"
    return "applied"
SUB = {
 "infra": [("mlops", "MLOps / LLMOps / ML 平台", r"mlops|llmops|ml ?ops|platform|\bml infra|ai infra|machine learning infra|serving|inference"),
           ("gpu", "GPU / HPC / 数据中心 / 芯片", r"\b(gpu|cuda|hpc|npu|asic)\b|high.performance|data cent|ai accelerator|silicon|chip|hardware|storage"),
           ("data", "AI 数据工程", r"data engineer|data platform|vector|data architect"),
           ("sec", "AI 安全", r"security|cyber"),
           ("cloud", "AI 云 / DevOps / SRE", r"devops|sre|site reliability|cloud|kubernetes|network|infra|systems?")],
 "applied": [("lead", "AI 负责人 / 总监", r"\b(head|director|vp|vice president|chief|avp)\b"),
             ("genai", "大模型 / Agent 应用工程师", r"\b(llms?|gen ?ai|genai|generative|agentic|agents?|rag|prompt|conversational|chatbot|large language)\b"),
             ("cvnlp", "视觉 / NLP / 语音", r"computer vision|\bcv\b|\bnlp\b|natural language|speech|vision|image"),
             ("sol", "AI 解决方案 / 咨询 / 架构", r"architect|consult|solution|pre-?sales|forward deployed|advisor|transformation"),
             ("pm", "AI 产品 / 项目", r"product (manager|owner|lead)|project|program|business analyst|delivery manager"),
             ("ds", "AI 数据科学家", r"data scientist|analyst|analytics"),
             ("mle", "AI / 机器学习工程师", r".")],
}
BLAB = {"infra": "AI Infra", "applied": "Applied AI", "research": "AI Research", "gov": "AI 治理 / 风险", "nontech": "AI 非技术岗"}
def subrole(b, t):
    for k, lab, rx in SUB.get(b, []):
        if re.search(rx, t, I): return k
    return b
SUBLAB = {k: lab for v in SUB.values() for k, lab, _ in v}; SUBLAB.update({"research": "AI 研究", "gov": "AI 治理 / 风险", "nontech": "AI 非技术岗"})
rows, dup = [], set()
for j in J:
    if not ai_relevant(j): continue
    key = (re.sub(r"\W+", " ", j["title"].lower()).strip(), j["company"])  # same title at same company = one role
    if key in dup: continue
    dup.add(key)
    j["intern"] = bool(re.search(r"\bintern(ship)?\b|\btrainee\b|attachment", j["title"], I) or ("Internship/Attachment" in j["emp"] and "Full Time" not in j["emp"]))
    j["bucket"] = bucket(j["title"]); j["sub"] = subrole(j["bucket"], j["title"])
    j["sal_ok"] = bool(j["min"] and j["max"] and j["min"] >= 500 and not ("Part Time" in j["emp"] and "Full Time" not in j["emp"]))
    j["mid"] = (j["min"] + j["max"]) / 2 if j["sal_ok"] else None
    j["age"] = max((TODAY - dt.date.fromisoformat(j["orig"] or j["posted"])).days, 1)
    j["agency"] = str(j["ssic"] or "").startswith("78")
    rows.append(j)
json.dump(rows, open("ai_jobs.json", "w"), ensure_ascii=False)
def q(v, p):
    v = sorted(v)
    if not v: return None
    i = (len(v) - 1) * p; lo = int(i); return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (i - lo)
def sal(g):
    m = [r["mid"] for r in g if r["sal_ok"] and not r["intern"]]
    return {"n": len(m), "p25": q(m, .25), "med": q(m, .5), "p75": q(m, .75), "p90": q(m, .9)} if m else None
def pct(g, f): return round(100 * sum(1 for r in g if f(r)) / len(g), 1) if g else None
def comp(g):
    g = [r for r in g if r["apps"] is not None]
    return {"apps_med": q([r["apps"] for r in g], .5), "apps_per_week_med": q([r["apps"] / r["age"] * 7 for r in g], .5),
            "views_med": q([r["views"] or 0 for r in g], .5), "apps_per_vac_med": q([r["apps"] / max(r["vac"] or 1, 1) for r in g], .5)}
def lvl(r): return (r["level"] or ["?"])[0]
LV = ["Fresh/entry level", "Non-executive", "Junior Executive", "Executive", "Senior Executive", "Professional", "Manager", "Middle Management", "Senior Management"]
SSIC = [("78", "招聘 / 外包中介"), ("62", "IT / 软件服务"), ("63", "信息服务 / 互联网"), ("58", "软件出版"), ("64", "金融"), ("65", "金融"), ("66", "金融"),
        ("72", "科研机构"), ("85", "高校 / 教育"), ("84", "政府 / 公共部门"), ("70", "管理咨询"), ("71", "工程 / 技术咨询"), ("26", "半导体 / 电子制造"),
        ("61", "电信"), ("86", "医疗"), ("46", "贸易 / 电商"), ("47", "贸易 / 电商"), ("49", "物流交通"), ("52", "物流交通"), ("35", "能源")]
def ind(r):
    s = str(r["ssic"] or "")
    for p, lab in SSIC:
        if s.startswith(p): return lab
    return "其他行业"
TOOLS = {"Python": r"\bpython\b", "SQL": r"\bsql\b", "Java": r"\bjava\b(?!script)", "Go": r"\bgolang\b|\bgo\b(?= |,)(?=.*(language|programming))", "C++": r"c\+\+", "Rust": r"\brust\b",
 "TypeScript/JS": r"typescript|javascript|node\.?js", "React": r"\breact\b",
 "PyTorch": r"pytorch", "TensorFlow": r"tensorflow", "JAX": r"\bjax\b", "scikit-learn": r"scikit|sklearn", "Hugging Face": r"hugging ?face|transformers library",
 "LangChain": r"langchain", "LangGraph": r"langgraph", "LlamaIndex": r"llama ?index", "OpenAI API": r"openai", "Claude/Anthropic": r"\bclaude\b|anthropic", "Gemini": r"\bgemini\b", "Llama": r"\bllama\b(?! ?index)",
 "RAG": r"\brag\b|retrieval.augmented", "Agents": r"\bagent(s|ic)?\b", "MCP": r"model context protocol|\bmcp\b", "Fine-tuning": r"fine.?tun", "LoRA/PEFT": r"\blora\b|\bpeft\b", "RLHF": r"rlhf|reinforcement learning from human",
 "Evaluation/evals": r"\bevals?\b|llm evaluation|model evaluation", "Prompt engineering": r"prompt engineering", "Vector DB": r"vector (db|database|store)|pinecone|milvus|weaviate|pgvector|faiss|qdrant|chroma",
 "CUDA": r"\bcuda\b", "Triton": r"\btriton\b", "TensorRT": r"tensorrt", "vLLM": r"\bvllm\b", "NCCL/InfiniBand": r"nccl|infiniband|rdma", "Slurm": r"\bslurm\b",
 "Kubernetes": r"kubernetes|\bk8s\b", "Docker": r"docker|container", "Terraform": r"terraform", "Ray": r"\bray\b", "Spark": r"\bspark\b", "Kafka": r"kafka", "Airflow": r"airflow",
 "MLflow": r"mlflow", "Kubeflow": r"kubeflow", "Databricks": r"databricks", "Snowflake": r"snowflake",
 "AWS": r"\baws\b|amazon web services|sagemaker|bedrock", "Azure": r"azure", "GCP": r"\bgcp\b|google cloud|vertex", "SageMaker": r"sagemaker", "Bedrock": r"bedrock", "Azure OpenAI": r"azure openai",
 "CI/CD": r"ci/cd|cicd|continuous integration", "Linux": r"\blinux\b", "Monitoring": r"prometheus|grafana|observability"}
REQ = {"PhD": r"\bph\.?d\b|doctorate", "Master's": r"master'?s|\bmsc\b|m\.sc", "Bachelor's": r"bachelor|degree in", "Mandarin/Chinese": r"mandarin|chinese", "SG citizen/PR only": r"singapore(an)? citizens?|singaporeans? only|citizens? (and|or|/) ?(pr|permanent)|sc/pr|\bsc\b ?/ ?\bpr\b",
 "Publications": r"publication|neurips|icml|cvpr|iclr|acl\b", "Security clearance": r"security clearance", "Hybrid/remote": r"hybrid|remote|work from home|wfh", "Startup": r"start-?up|series [abc]\b",
 "Stock/equity": r"\bstock|equity|esop|\brsu", "Bonus": r"\bbonus", "Travel": r"travel"}
def mine(g, D):
    return {k: pct(g, lambda r, rx=rx: re.search(rx, r["desc"], I)) for k, rx in D.items()}
S = {"total_relevant": len(rows), "with_salary": sum(r["sal_ok"] for r in rows), "vacancies": sum(r["vac"] or 1 for r in rows),
     "dates": [min(r["posted"] for r in rows), max(r["posted"] for r in rows)], "buckets": {}, "subs": {}}
for b in BLAB:
    g = [r for r in rows if r["bucket"] == b]; gn = [r for r in g if not r["intern"]]
    S["buckets"][b] = {"label": BLAB[b], "n": len(g), "share": round(100 * len(g) / len(rows), 1), "vac": sum(r["vac"] or 1 for r in g), "interns": sum(r["intern"] for r in g),
        "sal": sal(g), "comp": comp(g), "years_med": q([r["years"] for r in gn if r["years"] is not None], .5),
        "years_dist": dict(Counter(("0-1" if r["years"] <= 1 else "2-3" if r["years"] <= 3 else "4-6" if r["years"] <= 6 else "7+") for r in gn if r["years"] is not None)),
        "levels": Counter(lvl(r) for r in g).most_common(), "contract_pct": pct(gn, lambda r: "Contract" in r["emp"] or "Temporary" in r["emp"]),
        "agency_pct": pct(g, lambda r: r["agency"]), "fwa_pct": pct(g, lambda r: r["fwa"]), "reposted_pct": pct(g, lambda r: (r["reposts"] or 0) > 0),
        "eqa": Counter((r["eqa"] or "?")[:1] for r in g).most_common(), "industry": Counter(ind(r) for r in g).most_common(10),
        "companies": Counter(r["company"] for r in g if not r["agency"]).most_common(12),
        "tools": dict(sorted(mine(g, TOOLS).items(), key=lambda x: -x[1])), "req": mine(g, REQ),
        "mcf_skills": Counter(s for r in g for s in r["skills"]).most_common(20)}
for b in ("infra", "applied"):
    for k, lab, _ in SUB[b]:
        g = [r for r in rows if r["bucket"] == b and r["sub"] == k]
        if not g: continue
        gn = [r for r in g if not r["intern"]]
        S["subs"][k] = {"bucket": b, "label": lab, "n": len(g), "sal": sal(g), "comp": comp(g), "years_med": q([r["years"] for r in gn if r["years"] is not None], .5),
            "examples": [r["title"] for r in sorted(g, key=lambda r: -(r["mid"] or 0))[:6]]}
tech = [r for r in rows if r["bucket"] in ("infra", "applied", "research") and not r["intern"] and r["sal_ok"]]
S["by_level"] = {l: {b: sal([r for r in tech if lvl(r) == l and r["bucket"] == b]) for b in ("infra", "applied", "research")} for l in LV}
S["by_years"] = {k: {b: sal([r for r in tech if r["years"] is not None and lo <= r["years"] <= hi and r["bucket"] == b]) for b in ("infra", "applied")}
                 for k, lo, hi in (("0-1", 0, 1), ("2-3", 2, 3), ("4-6", 4, 6), ("7-9", 7, 9), ("10+", 10, 99))}
S["by_industry"] = {lab: sal([r for r in tech if ind(r) == lab]) for lab in set(ind(r) for r in tech)}
S["top_payers"] = sorted(((c, len(g), st.median(r["mid"] for r in g)) for c, g in
    ((c, [r for r in tech if r["company"] == c]) for c in set(r["company"] for r in tech if not r["agency"])) if len(g) >= 4), key=lambda x: -x[2])[:15]
S["top_hirers"] = Counter(r["company"] for r in rows if not r["agency"]).most_common(20)
S["agency_pct_all"] = pct(rows, lambda r: r["agency"])
S["weekly_posted"] = sorted(Counter(dt.date.fromisoformat(r["posted"]).isocalendar()[1] for r in rows).items())
S["orig_age_dist"] = dict(Counter("<=7d" if r["age"] <= 7 else "8-30d" if r["age"] <= 30 else "31-90d" if r["age"] <= 90 else ">90d" for r in rows))
S["district"] = Counter(d for r in rows for d in r["district"][:1]).most_common(8)
S["most_applied"] = [(r["title"], r["company"], r["apps"], r["mid"]) for r in sorted(rows, key=lambda r: -(r["apps"] or 0))[:12]]
S["highest_paid"] = [(r["title"], r["company"], r["min"], r["max"]) for r in sorted(tech, key=lambda r: -r["mid"])[:12]]
S["fresh_friendly"] = {b: pct([r for r in rows if r["bucket"] == b and not r["intern"]], lambda r: (r["years"] or 0) <= 1) for b in BLAB}
S["salary_vs_comp"] = {"tight_band_pct": pct([r for r in tech], lambda r: r["max"] / r["min"] <= 1.3), "wide_band_pct": pct(tech, lambda r: r["max"] / r["min"] >= 2)}
json.dump(S, open("stats.json", "w"), ensure_ascii=False, indent=1, default=list)
print(json.dumps(S, ensure_ascii=False, indent=0, default=list)[:60000])
