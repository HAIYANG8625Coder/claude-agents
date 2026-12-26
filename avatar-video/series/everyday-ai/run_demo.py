"""Chat-like run: documents attached to message 1, no tools, plain assistant.
python3 run_demo.py <topic folder> <run name> [prompts.json] [upto]   # resumes from the first missing turn"""
import base64, json, pathlib, subprocess, sys, tempfile, time
t=pathlib.Path(sys.argv[1]).resolve(); run=sys.argv[2]; pf=sys.argv[3] if len(sys.argv)>3 else "prompts.json"
P=json.loads((t/pf).read_text()); upto=int(sys.argv[4]) if len(sys.argv)>4 else len(P)
out=t/"runs"/run; out.mkdir(parents=True,exist_ok=True)
state=out/"session.jsonl"   # ignored by git
S=[json.loads(l) for l in state.read_text().splitlines()] if state.exists() else []
cwd=pathlib.Path(tempfile.gettempdir())/f"demo-{t.name}-{run}"; cwd.mkdir(exist_ok=True)
for i in range(len(S),upto):
    text=P[i]
    if text=="@ANSWERS": text=(out/"answers.md").read_text().strip()
    c=[]
    if i==0:
        for d in sorted((t/"docs").glob("*.pdf")):
            c.append({"type":"document","title":d.name,"source":{"type":"base64","media_type":"application/pdf","data":base64.b64encode(d.read_bytes()).decode()}})
    c.append({"type":"text","text":text})
    a=["claude","-p","--model","sonnet","--setting-sources","project","--strict-mcp-config","--tools","",
       "--system-prompt","You are Claude, a helpful assistant in a chat app. Reply in the user's language.",
       "--input-format","stream-json","--output-format","stream-json","--verbose"]
    if S: a+=["--resume",S[-1]["session"]]
    t0=time.time()
    r=subprocess.run(a,input=json.dumps({"type":"user","message":{"role":"user","content":c}})+"\n",capture_output=True,text=True,cwd=cwd,timeout=400)
    ev=[json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    res=[e for e in ev if e.get("type")=="result"]
    if not res or res[-1].get("is_error"): sys.exit(f"turn {i+1} failed: {r.stdout[-800:]} {r.stderr[-500:]}")
    models=sorted({e["message"]["model"] for e in ev if e.get("type")=="assistant"})
    s={"turn":i+1,"session":res[-1]["session_id"],"seconds":round(time.time()-t0,1),"usd":res[-1].get("total_cost_usd"),"model":models}
    S.append(s); state.open("a").write(json.dumps(s)+"\n")
    (out/f"turn{i+1}.md").write_text(f"> {text}\n\n{res[-1]['result']}\n"); print(t.name,run,s["turn"],s["seconds"],s["usd"],models)
(out/"stats.json").write_text(json.dumps([{k:v for k,v in s.items() if k!="session"} for s in S],indent=1))
