"""Five messy weekly sales tables of an invented coffee chain, plus the right answers.
  python3 make_tables.py <folder for the tables> <truth.json>      (standard library only)"""
import csv, datetime as dt, json, os, random, sys, zipfile
from xml.sax.saxutils import escape
out, truth = sys.argv[1:3]; os.makedirs(out, exist_ok=True); R = random.Random(20261214)
MENU = {"美式": 16, "拿铁": 22, "燕麦拿铁": 26, "抹茶拿铁": 25, "热巧克力": 20, "牛角包": 14, "芝士蛋糕": 28}
D0 = dt.date(2026, 12, 14)                                                   # Monday
def orders(code, n, busy):
    o = []
    for i in range(n):
        d = R.choices(range(7), [8, 8, 9, 9, 11, 16, 14])[0]; p = R.choices(list(MENU), [9, 12, 8, 5, 4, 7, 4])[0]
        o.append([f"{code}-{i + 1:04d}", D0 + dt.timedelta(d), p, R.choices([1, 2, 3, 4], busy)[0], MENU[p]])
    return sorted(o, key=lambda r: r[1])
serial = lambda d: ("D", (d - dt.date(1899, 12, 30)).days)
def xlsx(path, rows):
    def cell(v):
        if v is None: return "<c/>"
        if isinstance(v, tuple): return f'<c s="1"><v>{v[1]}</v></c>'
        if isinstance(v, (int, float)): return f"<c><v>{v}</v></c>"
        return f'<c t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>'
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'; T = "application/vnd.openxmlformats-officedocument.spreadsheetml."
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'; rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", head + f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{T}sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="{T}worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="{T}styles+xml"/></Types>')
        z.writestr("_rels/.rels", head + f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml", head + f'<workbook {ns} xmlns:r="{rel}"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", head + f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{rel}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="{rel}/styles" Target="styles.xml"/></Relationships>')
        z.writestr("xl/styles.xml", head + f'<styleSheet {ns}><fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0"/><xf numFmtId="14" applyNumberFormat="1"/></cellXfs></styleSheet>')
        z.writestr("xl/worksheets/sheet1.xml", head + f'<worksheet {ns}><sheetData>' + "".join("<row>" + "".join(map(cell, r)) + "</row>" for r in rows) + "</sheetData></worksheet>")
S = {"人民路店": orders("RM", 62, [6, 4, 2, 1]), "大学城店": orders("DX", 74, [8, 4, 1, 1]), "火车站店": orders("HC", 55, [9, 2, 1, 1]), "高新区店": orders("GX", 58, [5, 4, 3, 2]), "老街店": orders("LJ", 41, [7, 3, 1, 1])}
right = lambda o: sum(r[3] * r[4] for r in o)
# 1 人民路: clean, but a total row at the bottom
o = S["人民路店"]; xlsx(f"{out}/人民路店.xlsx", [["订单号", "日期", "商品", "数量", "单价", "金额"]] + [[r[0], serial(r[1]), r[2], r[3], r[4], r[3] * r[4]] for r in o] + [["合计", None, None, sum(r[3] for r in o), None, right(o)]])
# 2 大学城: other column names and order, amounts as text, 6 orders exported twice
o = S["大学城店"]; dup = R.sample(o, 6); rows = o[:]
for r in dup: rows.insert(R.randrange(len(rows)), r)
xlsx(f"{out}/大学城店 本周销售(1).xlsx", [["销售日期", "单号", "品名", "单价(元)", "件数", "销售额"]] + [[f"{r[1].month}月{r[1].day}日", r[0], r[2], r[4], r[3], f"¥{r[3] * r[4]:,.2f}"] for r in rows])
# 3 火车站: csv, two refunds
o = S["火车站店"]; ref = [r for r in o if r[3] == 1][3:5]
with open(f"{out}/火车站店导出.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["order_id", "date", "item", "qty", "price", "amount", "status"])
    for r in o: w.writerow([r[0], r[1].strftime("%Y/%m/%d"), r[2], r[3], r[4], r[3] * r[4], "完成"])
    for r in ref: w.writerow([r[0] + "-T", (min(r[1] + dt.timedelta(1), D0 + dt.timedelta(6))).strftime("%Y/%m/%d"), r[2], -r[3], r[4], -r[3] * r[4], "退款"])
# 4 高新区: 3 empty amounts, and one order with 500 instead of 5
o = S["高新区店"]; big = o[30]; big[2], big[4] = "拿铁", 22; big[3] = 5; empty = [o[8][0], o[20][0], o[44][0]]
xlsx(f"{out}/高新区店(最终版).xlsx", [["高新区店 12月14日-20日 销售明细"], [], ["订单号", "日期", "商品", "数量", "单价", "金额"]] + [[r[0], serial(r[1]), r[2], 500 if r is big else r[3], r[4], None if r[0] in empty else (500 * r[4] if r is big else r[3] * r[4])] for r in o])
# 5 老街: names with spaces and other spellings
o = S["老街店"]; alt = {"拿铁": "拿铁 ", "美式": "美式咖啡", "牛角包": "可颂（牛角包）"}
xlsx(f"{out}/老街店.xlsx", [["日期", "订单号", "商品", "数量", "单价", "金额"]] + [[r[1].isoformat(), r[0], alt.get(r[2], r[2]) if i % 3 == 0 else r[2], r[3], r[4], r[3] * r[4]] for i, r in enumerate(o)])
tot = {k: right(v) for k, v in S.items()}; tot["火车站店"] -= sum(r[3] * r[4] for r in ref)
raw = dict(tot); raw["高新区店"] += 495 * 22; item, day = {}, {}
for k, v in S.items():
    for r in v: item[r[2]] = item.get(r[2], 0) + r[3] * r[4]; day[r[1].isoformat()] = day.get(r[1].isoformat(), 0) + r[3] * r[4]
for r in ref: item[r[2]] -= r[3] * r[4]
naive = sum(raw.values()) + right(S["人民路店"]) + sum(r[3] * r[4] for r in dup) - sum(r[3] * r[4] for r in o if 0) - sum(r[3] * r[4] for r in S["高新区店"] if r[0] in empty)
json.dump({"total": sum(tot.values()), "stores": tot, "total_before_fix": sum(raw.values()), "gx_before_fix": raw["高新区店"], "naive_sum": naive, "items": item, "orders": sum(map(len, S.values())),
  "duplicates": sorted(r[0] for r in dup), "refunds": [r[0] for r in ref], "empty_amounts": empty, "wrong_quantity": big[0]}, open(truth, "w"), ensure_ascii=False, indent=1)
print(open(truth).read())
