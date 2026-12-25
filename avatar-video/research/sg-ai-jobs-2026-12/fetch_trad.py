"""Fetch traditional (non-AI) comparison postings from MyCareersFuture: DevOps/SRE/platform/cloud (vs AI Infra)
and software/backend/data roles (vs Applied AI). Saves trad_raw.json."""
import json, re, time, html, urllib.parse, urllib.request
Q = {"trad_infra": ["DevOps engineer", "site reliability engineer", "platform engineer", "cloud engineer", "infrastructure engineer"],
     "trad_app": ["software engineer", "backend engineer", "full stack developer", "data scientist", "data engineer"]}
def text(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()
seen = {}
for grp, qs in Q.items():
    for q in qs:
        for page in range(4):
            url = "https://api.mycareersfuture.gov.sg/v2/jobs?" + urllib.parse.urlencode({"search": q, "limit": 100, "page": page})
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))
            for j in d["results"]:
                if j["uuid"] in seen: continue
                s, m = j.get("salary") or {}, j["metadata"]
                seen[j["uuid"]] = {"title": j["title"], "company": (j.get("postedCompany") or {}).get("name"), "min": s.get("minimum"), "max": s.get("maximum"),
                    "years": j.get("minimumYearsExperience"), "emp": [e["employmentType"] for e in j.get("employmentTypes") or []],
                    "posted": m.get("newPostingDate"), "orig": m.get("originalPostingDate"), "apps": m.get("totalNumberJobApplication"),
                    "desc": text(j.get("description"))[:8000], "grp": grp, "q": q}
            print(grp, q, page, len(d["results"]), d.get("total"), flush=True)
            if (page + 1) * 100 >= d.get("total", 0): break
            time.sleep(0.3)
json.dump(list(seen.values()), open("trad_raw.json", "w"), ensure_ascii=False)
print("unique", len(seen))
