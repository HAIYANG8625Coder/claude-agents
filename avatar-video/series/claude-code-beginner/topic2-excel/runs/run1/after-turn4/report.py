#!/usr/bin/env python3
"""读取 sales/ 里的各店销售表（只读），生成 汇总.csv 和 报告.html。只用 Python 自带功能。

用法：python3 report.py
"""
import csv
import datetime as dt
import html
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
YEAR = 2026          # 大学城店的日期没写年份，按这一年算
BIG_QTY = 50         # 单笔数量达到这个数就先不计入，等人确认
# 只合并写法上明显是同一个东西的名字；“美式咖啡/美式”不在这里，留给老板确认
SAME_NAME = {"可颂（牛角包）": "牛角包"}
# 已经找人核实过的更正：只改计算用的数，不改原表。
CORRECTIONS = [
    {"store": "高新区店", "id": "GX-0011", "old_qty": 500, "new_qty": 5,
     "why": "问过店长，是打错了"},
]

COLUMNS = {
    "id": ("订单号", "单号", "order_id"),
    "date": ("日期", "销售日期", "date"),
    "item": ("商品", "品名", "item"),
    "qty": ("数量", "件数", "qty"),
    "price": ("单价", "单价(元)", "price"),
    "amount": ("金额", "销售额", "amount"),
}


def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        sheets = [n for n in names if re.match(r"xl/worksheets/.*\.xml$", n)]
        if len(sheets) != 1:
            sys.exit(f"{path.name}：有 {len(sheets)} 个工作表，程序只会处理 1 个，请检查。")
        shared = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("{*}si"):
                shared.append("".join(t.text or "" for t in si.iter() if t.tag.endswith("}t")))
        rows = []
        number = 0
        for row in ET.fromstring(z.read(sheets[0])).iterfind(".//{*}row"):
            number = int(row.get("r") or number + 1)
            cells = {}
            col = -1
            for c in row.findall("{*}c"):
                ref = c.get("r")
                if ref:
                    col = 0
                    for ch in re.match(r"[A-Z]+", ref).group():
                        col = col * 26 + ord(ch) - 64
                    col -= 1
                else:
                    col += 1
                value = "".join(x.text or "" for x in c.iter() if x.tag.endswith(("}t", "}v")))
                if c.get("t") == "s":
                    value = shared[int(value)]
                cells[col] = value
            width = max(cells, default=-1) + 1
            rows.append((number, [cells.get(i, "") for i in range(width)]))
        return rows


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(enumerate(csv.reader(f), start=1))


def parse_date(text):
    text = text.strip()
    if re.fullmatch(r"\d+(\.0+)?", text):
        return dt.date(1899, 12, 30) + dt.timedelta(days=int(float(text)))
    m = re.fullmatch(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", text)
    if m:
        return dt.date(*map(int, m.groups()))
    m = re.fullmatch(r"(\d{1,2})月(\d{1,2})日", text)
    if m:
        return dt.date(YEAR, *map(int, m.groups()))
    raise ValueError(text)


def number(text):
    text = text.replace("¥", "").replace("￥", "").replace(",", "").strip()
    return float(text) if text else None


def store_name(path):
    return re.match(r"(.+?店)", path.stem).group(1)


def load(path):
    rows = read_csv(path) if path.suffix.lower() == ".csv" else read_xlsx(path)
    for index, (_, cells) in enumerate(rows):
        names = [c.strip() for c in cells]
        if any(n in names for n in COLUMNS["id"]):
            break
    else:
        sys.exit(f"{path.name}：找不到列名那一行。")
    where = {}
    for key, options in COLUMNS.items():
        found = [names.index(o) for o in options if o in names]
        if not found:
            sys.exit(f"{path.name}：缺少“{options[0]}”这一列。")
        where[key] = found[0]
    status = names.index("status") if "status" in names else None

    records = []
    for line, cells in rows[index + 1:]:
        cells = cells + [""] * (len(names) - len(cells))
        if not any(c.strip() for c in cells):
            continue
        if any(c.strip() in ("合计", "总计", "小计") for c in cells):
            continue
        raw = {k: cells[i].strip() for k, i in where.items()}
        try:
            item = SAME_NAME.get(raw["item"], raw["item"])
            records.append({
                "store": store_name(path), "file": path.name, "line": line,
                "id": raw["id"], "date": parse_date(raw["date"]),
                "item": item, "raw_item": cells[where["item"]],
                "qty": number(raw["qty"]), "price": number(raw["price"]),
                "amount": number(raw["amount"]),
                "status": cells[status].strip() if status is not None else "",
            })
            if not raw["id"] or records[-1]["qty"] is None or records[-1]["price"] is None:
                raise ValueError("订单号、数量或单价是空的")
        except ValueError as error:
            sys.exit(f"{path.name} 第 {line} 行读不懂（{error}），请检查后再运行。")
    return records


def money(x):
    return f"{x:,.0f}" if x == int(x) else f"{x:,.2f}"


def correct(records):
    """套用已核实的更正，返回更正说明。对不上原表就停下。"""
    notes = []
    for c in CORRECTIONS:
        hits = [r for r in records if (r["store"], r["id"]) == (c["store"], c["id"])]
        if not hits or any(r["qty"] not in (c["old_qty"], c["new_qty"]) for r in hits):
            sys.exit(f"更正对不上原表：{c['store']} {c['id']}，请检查。")
        for r in hits:
            if r["qty"] == c["new_qty"]:
                continue  # 原表已经改对了
            old_amount = r["amount"]
            r["qty"], r["amount"] = c["new_qty"], c["new_qty"] * r["price"]
            notes.append(
                f"{c['store']} {c['id']}（{r['date'].month}/{r['date'].day}，{r['item']}，"
                f"表格第 {r['line']} 行）：数量 {c['old_qty']} → {c['new_qty']} 件，"
                f"金额 ¥{money(old_amount)} → ¥{money(r['amount'])}。{c['why']}；原表未改动。")
    return notes


def analyse(records):
    """分成：计入总额的、待确认的、去掉的重复行。"""
    groups = defaultdict(list)
    for r in records:
        groups[(r["store"], r["id"])].append(r)

    good, pending, duplicates = [], [], []
    for group in groups.values():
        versions = {(r["date"], r["item"], r["qty"], r["price"], r["amount"], r["status"])
                    for r in group}
        if len(versions) > 1:
            for r in group:
                pending.append((r, "同一个订单号，内容却不一样"))
            continue
        r = group[0]
        duplicates.extend(group[1:])
        if abs(r["qty"]) >= BIG_QTY:
            pending.append((r, f"数量 {money(r['qty'])} 件，远超平常，像录错了"))
        elif r["amount"] is None:
            pending.append((r, "金额是空的"))
        elif abs(r["qty"] * r["price"] - r["amount"]) > 0.005:
            pending.append((r, "金额和“数量×单价”对不上"))
        elif r["qty"] < 0 and (r["store"], r["id"].removesuffix("-T")) not in groups:
            pending.append((r, "退款找不到原订单"))
        elif r["status"] not in ("", "完成", "退款"):
            pending.append((r, f"状态是“{r['status']}”，不知道算不算"))
        else:
            good.append(r)
    return good, pending, duplicates


def total(rows, key="amount"):
    return sum(r[key] for r in rows)


def claimed(r):
    """待确认订单“如果属实”的金额。"""
    return r["amount"] if r["amount"] is not None else r["qty"] * r["price"]


def write_csv(path, stores, records, good, pending, duplicates):
    header = ["门店", "原始明细行数", "去掉的重复行", "计入行数", "计入件数（已扣退款）",
              "已扣退款金额（元）", "销售额（元，不含待确认）", "待确认单数",
              "待确认金额（元，如属实）"]
    table = []
    for s in stores:
        mine = [r for r in good if r["store"] == s]
        wait = [r for r, _ in pending if r["store"] == s]
        table.append([
            s,
            sum(r["store"] == s for r in records),
            sum(r["store"] == s for r in duplicates),
            len(mine),
            total(mine, "qty"),
            -sum(r["amount"] for r in mine if r["amount"] < 0),
            total(mine),
            len(wait),
            sum(claimed(r) for r in wait),
        ])
    table.append(["总计"] + [sum(row[i] for row in table) for i in range(1, len(header))])
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for row in table:
            w.writerow([int(v) if isinstance(v, float) and v.is_integer() else v for v in row])


def bars(data):
    top = max((v for _, v in data), default=0) or 1
    return "".join(
        f'<div class="bar"><span>{html.escape(k)}</span>'
        f'<i><b style="width:{max(v, 0) / top * 100:.1f}%"></b></i>'
        f'<em>¥{money(v)}</em></div>'
        for k, v in data)


def line_chart(days):
    width, height, left, right, top_pad, bottom = 640, 170, 30, 30, 22, 24
    top = max((v for _, v in days), default=0) or 1
    step = (width - left - right) / max(len(days) - 1, 1)
    points = [(left + i * step, top_pad + (1 - v / top) * (height - top_pad - bottom))
              for i, (_, v) in enumerate(days)]
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="每天销售额">',
           f'<line class="axis" x1="0" x2="{width}" y1="{height - bottom}" y2="{height - bottom}"/>',
           '<polyline class="trend" points="'
           + " ".join(f"{x:.1f},{y:.1f}" for x, y in points) + '"/>']
    for (day, v), (x, y) in zip(days, points):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5"/>'
                   f'<text x="{x:.1f}" y="{y - 8:.1f}">{money(v)}</text>'
                   f'<text class="day" x="{x:.1f}" y="{height - 7}">{day.month}/{day.day}</text>')
    return "".join(out) + "</svg>"


def write_html(path, stores, records, good, pending, duplicates, notes):
    fixed = "".join(f"<li>{html.escape(n)}</li>" for n in notes) or "<li>无</li>"
    grand = total(good)
    store_sales = sorted(((s, total([r for r in good if r["store"] == s])) for s in stores),
                         key=lambda x: -x[1])
    all_days = [r["date"] for r in records]
    first, last = min(all_days), max(all_days)
    days = [(d, total([r for r in good if r["date"] == d]))
            for d in (first + dt.timedelta(n) for n in range((last - first).days + 1))]

    qty, sales = Counter(), Counter()
    for r in good:
        qty[r["item"]] += r["qty"]
        sales[r["item"]] += r["amount"]
    ranked = sorted(qty, key=lambda k: (-qty[k], -sales[k]))[:5]
    top_rows = "".join(
        f"<tr><td>{i}</td><td>{html.escape(k)}</td><td>{money(qty[k])}</td>"
        f"<td>¥{money(sales[k])}</td></tr>" for i, k in enumerate(ranked, 1))

    questions = []
    for r, why in pending:
        value = (f"表上金额 ¥{money(r['amount'])}" if r["amount"] is not None
                 else f"按数量×单价应为 ¥{money(claimed(r))}")
        questions.append(
            f"<li><b>{r['store']} {html.escape(r['id'])}</b>（{r['date'].month}/{r['date'].day}，"
            f"{html.escape(r['item'])}，{money(r['qty'])} 件 × ¥{money(r['price'])}，"
            f"表格第 {r['line']} 行）：{html.escape(why)}。{value}，<strong>未计入</strong>。</li>")
    if qty["美式咖啡"] and qty["美式"]:
        questions.append(
            f"<li><b>“美式咖啡”和“美式”是同一种吗？</b>目前分开算：美式 {money(qty['美式'])} 件，"
            f"美式咖啡 {money(qty['美式咖啡'])} 件。若是同一种，合计 "
            f"{money(qty['美式'] + qty['美式咖啡'])} 件。不影响总额。</li>")

    waiting = sum(claimed(r) for r, _ in pending)
    refunds = [r for r in good if r["amount"] < 0]
    note = ""
    if pending:
        note = (f"另有 {len(pending)} 单待确认，没有算在内。如果它们全部属实，"
                f"总额会变成 ¥{money(grand + waiting)}。")

    path.write_text(f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>五店销售周报</title>
<style>
body{{font:13px/1.45 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#1c2430;background:#fff;max-width:720px;margin:0 auto;padding:16px}}
h1{{font-size:19px;margin:0}} h2{{font-size:14px;margin:12px 0 4px;border-bottom:1px solid #d5dbe3}}
.total{{font-size:34px;font-weight:700;color:#1f5fa8}} .note{{background:#fff4d6;padding:6px 10px;border-radius:4px}}
.bar{{display:flex;align-items:center;gap:8px;margin:3px 0}} .bar span{{width:74px}} .bar i{{flex:1}}
.bar b{{display:block;height:13px;background:#2f74c0;border-radius:2px}} .bar em{{width:64px;text-align:right;font-style:normal}}
svg{{width:100%;height:auto}} .trend{{fill:none;stroke:#2f74c0;stroke-width:2}} circle{{fill:#2f74c0}}
.axis{{stroke:#d5dbe3}} text{{font-size:11px;text-anchor:middle;fill:#1c2430}} .day{{fill:#667}}
table{{width:100%;border-collapse:collapse}} th,td{{text-align:right;padding:2px 6px;border-bottom:1px solid #eee}}
th:nth-child(2),td:nth-child(2){{text-align:left}}
ul{{margin:4px 0;padding-left:18px}} footer{{color:#667;font-size:11px;margin-top:10px}}
*{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
@page{{size:A4;margin:10mm}} @media print{{body{{padding:0;font-size:12px}}}}
</style></head><body>
<h1>五店销售周报　{first.month}月{first.day}日 – {last.month}月{last.day}日</h1>
<div>已确认总销售额（已扣退款）</div>
<div class="total">¥{money(grand)}</div>
<div class="note">{note or "没有待确认的订单。"}</div>
<h2>各店销售额</h2>{bars(store_sales)}
<h2>每天销售额（元）</h2>{line_chart(days)}
<h2>卖得最好的五样（按件数）</h2>
<table><tr><th>名次</th><th>商品</th><th>件数</th><th>销售额</th></tr>{top_rows}</table>
<h2>已按核实结果更正</h2><ul>{fixed}</ul>
<h2>需要您确认</h2><ul>{"".join(questions) or "<li>无</li>"}</ul>
<footer>处理方式：重复订单只算一次（去掉 {len(duplicates)} 行）；不读表里的合计行；
扣除退款 {len(refunds)} 笔共 ¥{money(-total(refunds))}（记在退款当天）；
“可颂（牛角包）”并入“牛角包”，商品名前后空格忽略；没写年份的日期按 {YEAR} 年。
图表都不含待确认订单。示例数据。</footer>
</body></html>
""", encoding="utf-8")


def main():
    files = sorted(p for p in (BASE / "sales").iterdir()
                   if p.suffix.lower() in (".xlsx", ".csv") and not p.name.startswith(("~$", ".")))
    if len(files) != 5:
        sys.exit(f"sales 文件夹里应该有 5 张表，现在找到 {len(files)} 张。")
    records = [r for p in files for r in load(p)]
    stores = [store_name(p) for p in files]
    notes = correct(records)
    good, pending, duplicates = analyse(records)
    write_csv(BASE / "汇总.csv", stores, records, good, pending, duplicates)
    write_html(BASE / "报告.html", stores, records, good, pending, duplicates, notes)
    print(f"已确认总销售额：{money(total(good))} 元")
    print(f"待确认 {len(pending)} 单，如全部属实另加 {money(sum(claimed(r) for r, _ in pending))} 元")


if __name__ == "__main__":
    main()
