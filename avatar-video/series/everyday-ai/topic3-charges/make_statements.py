"""Three invented card statements with six repeat charges. python3 make_statements.py <outdir>"""
import random, sys, json, pathlib
R=random.Random(7); out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
months=[("2026-09",30),("2026-10",31),("2026-11",30)]
rep=[("STARLIGHT VIDEO",5,[18.98,18.98,21.98]),("CLOUDBOX STORAGE",9,[3.98]*3),("TUNEHILL MUSIC",14,[10.98]*3),
     ("FITLOOP GYM",1,[88.00]*3),("PTX*DIGITAL SVC",21,[14.90]*3)]
annual=("HOMEGUARD PLAN",1,17,128.00)   # once, October
shops=[("GREENBASKET MART",18,95),("KOPI CORNER",2.2,7.5),("NOODLE HOUSE",6,14),("TRANSIT TOP-UP",20,20),
       ("PAGE ONE BOOKS",12,40),("CITY PHARMACY",6,35),("RIDEGO TRIP",8,26),("LITTLE OVEN BAKERY",4,16)]
total={};alltx=[]
for i,(m,d) in enumerate(months):
    tx=[(day,n,p[i]) for n,day,p in rep]
    if i==annual[1]: tx.append((annual[2],annual[0],annual[3]))
    for _ in range(26):
        n,a,b=R.choice(shops); tx.append((R.randint(1,d),n,round(R.uniform(a,b),2)))
    if i==1: tx.append((23,"PAGE ONE BOOKS REFUND",-24.50))
    tx.sort(); total[m]=round(sum(t[2] for t in tx),2); alltx+=[(m,)+t for t in tx]
    L=[f"# 信用卡账单 {m}（示例）","","SAMPLE STATEMENT. 商家和金额都是编的。姓名、卡号、地址已删除。","","| 日期 | 商家 | 金额 (S$) |","|---|---|---|"]
    L+=[f"| {m}-{x:02d} | {n} | {a:.2f} |" for x,n,a in tx]+[f"| | **本月合计** | **{total[m]:.2f}** |"]
    (out/f"statement-{m}.md").write_text("\n".join(L)+"\n")
truth={"month_totals":total,"monthly":{n:{"prices":p,"year_at_latest":round(p[-1]*12,2)} for n,_,p in rep},
 "annual":{annual[0]:annual[3]},"year_total_five_monthly":round(sum(p[-1]*12 for *_,p in rep),2)}
truth["year_total_all_six"]=round(truth["year_total_five_monthly"]+annual[3],2)
(out/"truth.json").write_text(json.dumps(truth,indent=1,ensure_ascii=False)); print(json.dumps(truth,indent=1))
