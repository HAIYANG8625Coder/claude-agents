"""Fetch open MyCareersFuture postings for AI infra + applied AI search terms (public API).
Saves slim records (with plain-text description) to raw.json."""
import json, re, time, html, urllib.parse, urllib.request
INFRA = ["AI infrastructure", "ML platform", "MLOps", "LLMOps", "GPU", "CUDA", "HPC", "high performance computing",
         "inference", "model serving", "distributed training", "AI data centre", "AI data center", "GPU cluster",
         "AI platform engineer", "machine learning infrastructure", "AI SRE", "AI accelerator", "AI chip", "NPU",
         "Kubernetes machine learning", "data engineer AI", "vector database", "AI security", "AI governance"]
APPLIED = ["AI engineer", "applied AI", "applied scientist", "machine learning engineer", "LLM", "large language model",
           "generative AI", "GenAI", "agentic", "AI agent", "RAG", "prompt engineer", "AI solutions", "AI solution architect",
           "AI consultant", "AI product manager", "AI developer", "AI software engineer", "forward deployed engineer",
           "computer vision", "NLP", "natural language processing", "speech recognition", "recommendation system",
           "AI automation", "conversational AI", "chatbot", "AI specialist", "AI lead", "head of AI",
           "artificial intelligence", "machine learning", "deep learning", "AI research", "research scientist",
           "AI intern", "machine learning intern", "data scientist"]
def text(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()
seen = {}
for grp, Q in (("infra", INFRA), ("applied", APPLIED)):
    for q in Q:
        page = 0
        while True:
            url = "https://api.mycareersfuture.gov.sg/v2/jobs?" + urllib.parse.urlencode({"search": q, "limit": 100, "page": page})
            for attempt in range(3):
                try:
                    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60)); break
                except Exception as e:
                    print("retry", q, page, e); time.sleep(3)
            else: break
            for j in d["results"]:
                if j["uuid"] in seen: seen[j["uuid"]]["q"].append(q); continue
                s, m, pc = j.get("salary") or {}, j["metadata"], j.get("postedCompany") or {}
                seen[j["uuid"]] = {
                    "id": m.get("jobPostId"), "url": m.get("jobDetailsUrl"), "title": j["title"],
                    "company": pc.get("name"), "ssic": pc.get("ssicCode2020") or pc.get("ssicCode"), "emp_count": pc.get("employeeCount"),
                    "hiring": (j.get("hiringCompany") or {}).get("name") if j.get("hiringCompany") else None,
                    "min": s.get("minimum"), "max": s.get("maximum"), "stype": (s.get("type") or {}).get("salaryType"), "hide_salary": m.get("isHideSalary"),
                    "level": [p["position"] for p in j.get("positionLevels") or []], "years": j.get("minimumYearsExperience"),
                    "emp": [e["employmentType"] for e in j.get("employmentTypes") or []],
                    "cat": [c["category"] for c in j.get("categories") or []],
                    "fwa": [f.get("flexibleWorkArrangement") or f.get("name") or str(f) for f in j.get("flexibleWorkArrangements") or []],
                    "schemes": [(sc.get("scheme") or {}).get("scheme") if isinstance(sc.get("scheme"), dict) else str(sc) for sc in j.get("schemes") or []],
                    "eqa": j.get("ssecEqa"), "fos": j.get("ssecFos"), "ssoc": j.get("ssocCode"), "vac": j.get("numberOfVacancies"),
                    "district": [x.get("location") for x in (j.get("address") or {}).get("districts") or []],
                    "posted": m.get("newPostingDate"), "orig": m.get("originalPostingDate"), "expiry": m.get("expiryDate"),
                    "views": m.get("totalNumberOfView"), "apps": m.get("totalNumberJobApplication"), "reposts": m.get("repostCount"),
                    "skills": [k["skill"] for k in j.get("skills") or []], "desc": text(j.get("description"))[:8000],
                    "grp": grp, "q": [q]}
            print(grp, q, page, len(d["results"]), d.get("total"), flush=True)
            page += 1
            if page * 100 >= d.get("total", 0) or page >= 10: break
            time.sleep(0.3)
json.dump(list(seen.values()), open("raw.json", "w"), ensure_ascii=False)
print("unique", len(seen))
