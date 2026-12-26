import subprocess,time,json,sys
out=open(sys.argv[1],"w"); last=None; t0=time.time()
while True:
    r=subprocess.run(["tmux","capture-pane","-e","-p","-t","demo1"],capture_output=True,text=True)
    if r.returncode: break
    p=subprocess.run(["tmux","display-message","-p","-t","demo1","#{cursor_x},#{cursor_y},#{cursor_flag}"],capture_output=True,text=True).stdout.strip()
    if (r.stdout,p)!=last: last=(r.stdout,p); out.write(json.dumps({"t":round(time.time()-t0,2),"s":r.stdout,"c":p},ensure_ascii=False)+"\n"); out.flush()
    time.sleep(.08)
