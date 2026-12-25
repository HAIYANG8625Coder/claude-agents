#!/usr/bin/env python3
"""读取 sales/ 里五家店的周销售表（只读），生成 汇总.csv 和 报告.html。

用法：python3 report.py
只用 Python 自带的库。
"""
import csv
import html
import io
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SALES = ROOT / "sales"

STORES = ["人民路店", "大学城店", "老街店", "高新区店", "火车站店"]
WEEK_START, WEEK_END = date(2026, 12, 14), date(2026, 12, 20)
MAX_QTY = 20  # 单笔超过这个件数就不计入，等人确认
NAMES = {"美式咖啡": "美式", "可颂（牛角包）": "牛角包"}  # 同一商品的不同写法
# 已确认的录入错误。只在算的时候改，原表不动；原表的数和这里的“原数量”对不上就不套用。
CORRECTIONS = {
    ("高新区店", "GX-0011"): {"old_qty": 500, "old_amount": 11000, "qty": 5, "source": "已向店长确认是打错了"},
}
COLUMNS = {
    "id": ("订单号", "单号", "order_id"),
    "date": ("日期", "销售日期", "date"),
    "item": ("商品", "品名", "item"),
    "qty": ("数量", "件数", "qty"),
    "price": ("单价", "单价(元)", "price"),
    "amount": ("金额", "销售额", "amount"),
}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


# ---------- 读表 ----------

def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        sheets = ET.fromstring(z.read("xl/workbook.xml")).findall(f"{NS}sheets/{NS}sheet")
        if len(sheets) != 1:
            sys.exit(f"{path.name} 有 {len(sheets)} 个工作表，脚本只认 1 个，请先确认。")
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in rels if r.get("Id") == sheets[0].get(f"{REL}id"))
        target = target.lstrip("/") if target.startswith("/") else posixpath.join("xl", target)
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(f"{NS}si"):
                parts = si.findall(f"{NS}t") + si.findall(f"{NS}r/{NS}t")
                shared.append("".join(t.text or "" for t in parts))
        rows = []
        for n, row in enumerate(ET.fromstring(z.read(target)).iter(f"{NS}row"), 1):
            cells = {}
            col = -1
            for c in row.findall(f"{NS}c"):
                ref = c.get("r")
                if ref:
                    col = 0
                    for ch in re.match(r"[A-Z]+", ref).group():
                        col = col * 26 + ord(ch) - 64
                    col -= 1
                else:
                    col += 1
                kind, v = c.get("t"), c.findtext(f"{NS}v")
                if kind == "inlineStr":
                    cells[col] = "".join(t.text or "" for t in c.iter(f"{NS}t"))
                elif kind == "s":
                    cells[col] = shared[int(v)]
                else:
                    cells[col] = v or ""
            width = max(cells, default=-1) + 1
            rows.append((int(row.get("r") or n), [cells.get(i, "") for i in range(width)]))
    return rows


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(enumerate(csv.reader(f), 1))


def number(text):
    text = str(text).replace("¥", "").replace("￥", "").replace(",", "").strip()
    try:
        return float(text) if text else None
    except ValueError:
        return None


def parse_date(text):
    text = str(text).strip()
    try:
        if re.fullmatch(r"\d{5}(\.0+)?", text):  # Excel 日期序号
            return date(1899, 12, 30) + timedelta(days=int(float(text)))
        m = re.fullmatch(r"(\d{1,2})月(\d{1,2})日", text)
        if m:  # 没写年份，按报告周的年份
            return date(WEEK_START.year, int(m[1]), int(m[2]))
        m = re.fullmatch(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", text)
        if m:
            return date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        pass
    return None


def find_files():
    files = [p for p in SALES.iterdir()
             if p.suffix.lower() in (".xlsx", ".csv") and not p.name.startswith(("~", "."))]
    found = {}
    for store in STORES:
        match = [p for p in files if p.name.startswith(store)]
        if len(match) != 1:
            sys.exit(f"{store} 应该正好有 1 个文件，实际找到 {len(match)} 个。")
        found[store] = match[0]
    extra = set(files) - set(found.values())
    if extra:
        sys.exit("sales/ 里有认不出的文件：" + "、".join(p.name for p in extra))
    return found


# ---------- 清理和核对 ----------

def load_store(store, path, pending, notes):
    rows = read_csv(path) if path.suffix.lower() == ".csv" else read_xlsx(path)
    for h, (_, row) in enumerate(rows):
        head = [str(x).strip() for x in row]
        if any(x in head for x in COLUMNS["id"]):
            break
    else:
        sys.exit(f"{path.name} 找不到表头。")
    idx = {}
    for key, names in COLUMNS.items():
        idx[key] = next((head.index(n) for n in names if n in head), None)
        if idx[key] is None:
            sys.exit(f"{path.name} 缺少列：{'/'.join(names)}")
    status_col = next((head.index(n) for n in ("status", "状态") if n in head), None)

    records, seen = [], {}
    dup_count, dup_amount = 0, 0.0
    for line, row in rows[h + 1:]:
        row = row + [""] * (len(head) - len(row))
        if not any(str(x).strip() for x in row):
            continue
        raw = {k: str(row[i]).strip() for k, i in idx.items()}
        if any(str(x).strip() in ("合计", "总计", "小计") for x in row):
            notes["total_rows"].append(f"{store}第 {line} 行")
            continue
        status = str(row[status_col]).strip() if status_col is not None else "完成"
        rec = {
            "store": store, "line": line, "id": raw["id"], "date": parse_date(raw["date"]),
            "item": NAMES.get(raw["item"], raw["item"]), "qty": number(raw["qty"]),
            "price": number(raw["price"]), "amount": number(raw["amount"]),
            "status": status, "refund": status == "退款", "raw_date": raw["date"],
        }
        fix = CORRECTIONS.get((store, rec["id"]))
        if fix and rec["qty"] == fix["old_qty"] and rec["amount"] == fix["old_amount"]:
            rec["qty"], rec["amount"] = fix["qty"], fix["qty"] * rec["price"]
            notes["fixed"].append({**rec, **{k: fix[k] for k in ("old_qty", "old_amount", "source")}})
        key = tuple(rec[k] for k in ("id", "date", "item", "qty", "price", "amount", "status"))
        if rec["id"] and key in seen:
            dup_count += 1
            dup_amount += seen[key]["amount"] or 0
            notes["dups"].append(f"{store} {rec['id']}")
            continue
        seen[key] = rec
        records.append(rec)

    by_id = defaultdict(list)
    for r in records:
        by_id[r["id"]].append(r)

    good = []
    for r in records:
        why = None
        if not r["id"]:
            why = "没有单号"
        elif len(by_id[r["id"]]) > 1:
            why = "单号相同但内容不一样，不知道哪条对"
        elif not r["item"] or r["qty"] is None or r["price"] is None:
            why = "商品、数量或单价缺失或认不出"
        elif r["date"] is None or not WEEK_START <= r["date"] <= WEEK_END:
            why = f"日期“{r['raw_date']}”认不出或不在本周"
        elif r["status"] not in ("完成", "退款"):
            why = f"状态“{r['status']}”认不出"
        elif abs(r["qty"]) > MAX_QTY:
            why = f"一笔 {r['qty']:g} 件，远超平常，怀疑录错"
        elif r["refund"] != (r["qty"] < 0):
            why = "状态和数量正负号对不上"
        elif r["refund"] and not any(
                o["id"] == r["id"].removesuffix("-T") and o["item"] == r["item"]
                and o["price"] == r["price"] and o["qty"] >= -r["qty"] for o in records):
            why = "退款找不到对应的原订单"
        elif r["amount"] is not None and abs(r["amount"] - r["qty"] * r["price"]) > 0.005:
            why = "金额和“数量×单价”对不上"
        if why:
            pending.append({**r, "why": why})
            continue
        if r["amount"] is None:
            r["amount"] = r["qty"] * r["price"]
            notes["filled"].append(r)
        good.append(r)

    summary = {
        "门店": store,
        "计入笔数": len(good),
        "净件数": sum(r["qty"] for r in good),
        "退款金额(元)": -sum(r["amount"] for r in good if r["refund"]),
        "销售额(元)": sum(r["amount"] for r in good),
        "去掉的重复行数": dup_count,
        "去掉的重复金额(元)": dup_amount,
        "待确认笔数(未计入)": sum(p["store"] == store for p in pending),
    }
    return good, summary


# ---------- 输出 ----------

def money(x):
    return f"{x:,.0f}" if x == round(x) else f"{x:,.2f}"


def clean(x):
    return int(x) if isinstance(x, float) and x.is_integer() else x


def esc(x):
    return html.escape(str(x))


def bar_path(x, y, w, h, horizontal):
    """数据端圆角、基线端直角的柱子。"""
    r = min(4, w / 2, h / 2)
    if horizontal:
        return (f"M{x},{y}h{w - r}q{r},0 {r},{r}v{h - 2 * r}q0,{r} {-r},{r}h{-(w - r)}z")
    return (f"M{x},{y + h}v{-(h - r)}q0,{-r} {r},{-r}h{w - 2 * r}q{r},0 {r},{r}v{h - r}z")


def hbar_chart(data, label):
    """data: [(名称, 数值, 右侧文字)]；数值最高的那条突出显示。"""
    top = max([v for _, v, _ in data] + [1])
    out = [f'<svg viewBox="0 0 360 {len(data) * 30}" role="img" aria-label="{esc(label)}">']
    for i, (name, v, text) in enumerate(data):
        y = i * 30 + 6
        best = " top" if v == top else ""
        w = max(v, 0) / top * 145
        out.append(f'<g class="item{best}"><title>{esc(name)}：{esc(text)}</title>'
                   f'<rect class="hit" x="0" y="{i * 30}" width="360" height="30"/>'
                   f'<text x="70" y="{y + 13}" text-anchor="end">{esc(name)}</text>')
        if w > 0:
            out.append(f'<path class="bar" d="{bar_path(78, y, w, 18, True)}"/>')
        out.append(f'<text class="val" x="{84 + w}" y="{y + 13}">{esc(text)}</text></g>')
    return "".join(out) + "</svg>"


def trend_chart(days):
    """days: [(日期, 金额)]"""
    top = max([v for _, v in days] + [1])
    out = ['<svg viewBox="0 0 720 180" role="img" aria-label="每天销售额趋势">'
           '<line class="grid" x1="10" x2="710" y1="155" y2="155"/>']
    for i, (d, v) in enumerate(days):
        x = 60 + i * 100
        h = max(v, 0) / top * 125
        best = v == top
        name = day_name(d)
        out.append(f'<g class="item{" top" if best else ""}"><title>{name}：{money(v)} 元</title>'
                   f'<rect class="hit" x="{x - 50}" y="0" width="100" height="180"/>')
        if h > 0:
            out.append(f'<path class="bar" d="{bar_path(x - 28, 155 - h, 56, h, False)}"/>')
        out.append(f'<text class="val" x="{x}" y="{148 - h:.1f}" text-anchor="middle">{money(v)}</text>'
                   f'<text class="axis" x="{x}" y="173" text-anchor="middle">'
                   f'{name}{" · 最忙" if best else ""}</text></g>')
    return "".join(out) + "</svg>"


def day_name(d):
    return f"{d.month}/{d.day} 周{'一二三四五六日'[d.weekday()]}"


CSS = """
:root{color-scheme:light}
body{margin:0;background:#eadfce;color:#3b2418;font:13px/1.5 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:780px;margin:0 auto;background:#f8f1e6;padding-bottom:12px}
header{background:#3b2418;color:#f8f1e6;padding:18px 24px}
.kicker{font-size:12px;letter-spacing:2px;color:#e3c29b}
h1{font-size:22px;line-height:1.45;margin:6px 0 0}
h2{font-size:14px;margin:0 0 8px}
.body{padding:0 24px}
.tiles{display:grid;grid-template-columns:1.3fr 1fr 1fr;gap:12px;margin-top:14px}
.tile,.card{background:#fffaf3;border:1px solid #e6d5bf;border-radius:10px;padding:10px 14px}
.tile.accent{background:#a63d1b;border-color:#a63d1b;color:#fff}
.num{font-size:34px;font-weight:700;line-height:1.2;white-space:nowrap}
.tile:first-child .num{font-size:44px}
.label,.note{font-size:12px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.card,.ask{margin-top:12px}
svg{width:100%;height:auto;display:block}
svg text{font-size:12px;fill:#3b2418}svg .axis{fill:#6f5646}
.bar{fill:#c59a6d}.top .bar{fill:#a63d1b}.top text{font-weight:700}.grid{stroke:#d9c5aa}
.hit{fill:transparent}g:hover .hit{fill:rgba(59,36,24,.06)}
.ask{background:#fdf0d5;border-left:5px solid #c98a1b;border-radius:8px;padding:8px 14px}
.ask p{margin:0}
table{border-collapse:collapse;width:100%;font-size:12px}
td,th{border-bottom:1px solid #e6d5bf;padding:3px 6px;text-align:left;vertical-align:top}
.foot{color:#6f5646;font-size:11px;margin:10px 0 0}
@media (max-width:600px){.two,.tiles{grid-template-columns:1fr}}
@media print{@page{size:A4;margin:10mm}body{background:#fff;zoom:.9}main{max-width:none}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""


def build_html(summaries, records, pending, notes):
    total = sum(r["amount"] for r in records)
    refunds = sum(s["退款金额(元)"] for s in summaries)

    stores = sorted(((s["门店"], s["销售额(元)"]) for s in summaries), key=lambda x: -x[1])
    held = {p["store"] for p in pending}
    store_svg = hbar_chart(
        [(n, v, f"{money(v)} 元" + ("（有待确认）" if n in held else "")) for n, v in stores],
        "五家店销售额对比")

    items = defaultdict(lambda: [0, 0])
    for r in records:
        items[r["item"]][0] += r["qty"]
        items[r["item"]][1] += r["amount"]
    best = sorted(items.items(), key=lambda kv: (-kv[1][0], -kv[1][1]))[:5]
    item_svg = hbar_chart([(n, q, f"{q:g} 件 · {money(a)} 元") for n, (q, a) in best], "卖得最好的五样")

    days = [(WEEK_START + timedelta(days=i), 0) for i in range((WEEK_END - WEEK_START).days + 1)]
    days = [(d, sum(r["amount"] for r in records if r["date"] == d)) for d, _ in days]

    asks = []
    for p in pending:
        amount = "金额不明" if p["amount"] is None else f"表上金额 {money(p['amount'])} 元"
        qty = "?" if p["qty"] is None else f"{p['qty']:g}"
        asks.append((f"{p['store']} {p['id'] or '(无单号)'}（第 {p['line']} 行）",
                     f"{p['item']} × {qty}，{amount}。{p['why']}。", "没有计入"))
    if notes["filled"]:
        detail = "；".join(f"{r['id']} {r['item']} {r['qty']:g}×{r['price']:g}={money(r['amount'])}"
                          for r in notes["filled"])
        stores_filled = "、".join(dict.fromkeys(r["store"] for r in notes["filled"]))
        asks.append((f"{stores_filled}金额空白", f"按数量×单价补算：{detail}。如有打折或免单请告知。",
                     f"已计入 {money(sum(r['amount'] for r in notes['filled']))} 元"))
    ask_rows = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in asks)
    ask_block = (f"<table><tr><th>哪一笔</th><th>问题</th><th>现在怎么算</th></tr>{ask_rows}</table>"
                 if asks else "<p>没有。</p>")

    dup_amount = sum(s["去掉的重复金额(元)"] for s in summaries)
    fixed_block = "".join(
        f"<p><b>{esc(r['store'])} {esc(r['id'])}</b>（第 {r['line']} 行，{esc(r['item'])}）："
        f"原表 {r['old_qty']:g} 杯、{money(r['old_amount'])} 元，改为 {r['qty']:g} 杯、{money(r['amount'])} 元。"
        f"{esc(r['source'])}。总销售额按改正后计算；原表未改。</p>"
        for r in notes["fixed"])
    if fixed_block:
        fixed_block = f'<div class="ask"><h2>已改正</h2>{fixed_block}</div>'
    busy_day, busy = max(days, key=lambda x: x[1])
    best_store, best_sales = stores[0]
    weekday = "周" + "一二三四五六日"[busy_day.weekday()]
    share = busy / total * 100
    headline = f"{weekday}是本周最忙的一天，卖了 {money(busy)} 元（占全周 {share:.0f}%）；{best_store}以 {money(best_sales)} 元领跑五店。"

    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>门店周销售报告</title><style>{CSS}</style></head><body><main>
<header><div class="kicker">咖啡周报　·　{WEEK_START:%Y年%m月%d日} – {WEEK_END:%m月%d日}　·　示例数据</div>
<h1>{esc(headline)}</h1></header>
<div class="body">
<div class="tiles">
<div class="tile"><div class="label">本周总销售额</div><div class="num">{money(total)} 元</div>
<div class="note">已扣退款 {money(refunds)} 元{f"；另有 {len(pending)} 笔待确认，未计入" if pending else ""}</div></div>
<div class="tile accent"><div class="label">卖得最好的店</div><div class="num">{money(best_sales)} 元</div><div class="note">{esc(best_store)}</div></div>
<div class="tile accent"><div class="label">最忙的一天</div><div class="num">{money(busy)} 元</div><div class="note">{day_name(busy_day)}</div></div>
</div>
<div class="two">
<section class="card"><h2>各店销售额</h2>{store_svg}</section>
<section class="card"><h2>卖得最好的五样（按件数）</h2>{item_svg}</section>
</div>
<section class="card"><h2>每天销售额（元）</h2>{trend_chart(days)}</section>
{fixed_block}
<div class="ask"><h2>需要您确认</h2>{ask_block}</div>
<p class="foot">算法：完全相同的重复行只算一次（去掉 {len(notes['dups'])} 行，{money(dup_amount)} 元）；表里的合计行不计；
退款按退款当天扣减；超过 {MAX_QTY} 件的单笔先不计。“美式咖啡”并入“美式”，“可颂（牛角包）”并入“牛角包”。
没写年份的日期按 {WEEK_START.year} 年。原始表格未改动。</p>
</div></main></body></html>
"""


def main():
    pending = []
    notes = {"total_rows": [], "dups": [], "filled": [], "fixed": []}
    records, summaries = [], []
    for store, path in find_files().items():
        good, summary = load_store(store, path, pending, notes)
        records += good
        summaries.append(summary)

    total_row = {k: ("总计" if k == "门店" else sum(s[k] for s in summaries)) for k in summaries[0]}
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(total_row))
    writer.writeheader()
    for s in summaries + [total_row]:
        writer.writerow({k: clean(v) for k, v in s.items()})
    # utf-8-sig 带 BOM，Excel 打开中文不乱码
    (ROOT / "汇总.csv").write_bytes(buf.getvalue().encode("utf-8-sig"))
    (ROOT / "报告.html").write_text(build_html(summaries, records, pending, notes), encoding="utf-8")

    for s in summaries + [total_row]:
        print(f"{s['门店']}: {money(s['销售额(元)'])} 元")
    print(f"待确认（未计入）{len(pending)} 笔：" + "；".join(f"{p['store']} {p['id']} {p['why']}" for p in pending))
    print(f"补算空白金额 {len(notes['filled'])} 笔；去重 {len(notes['dups'])} 行；跳过合计行 {len(notes['total_rows'])} 行")


if __name__ == "__main__":
    main()
