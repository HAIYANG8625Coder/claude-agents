#!/usr/bin/env python3
"""整理下载文件夹。默认只预览；--go 才移动；--undo 全部放回。

用法：python3 sort.py [文件夹] [--go | --undo]
不写文件夹时，整理 sort.py 旁边的 Downloads-copy。
"""
import argparse
import csv
import hashlib
import os
import re
import sys
from pathlib import Path

LOG_NAME = "整理清单.csv"
DUP_DIR = "待确认删除"
PARTIAL = {".crdownload", ".part", ".partial", ".download"}
NUMBERED = re.compile(r" \(\d+\)$")


def category(path):
    name, ext = path.name.lower(), path.suffix.lower()
    if ext in {".png", ".jpg", ".jpeg"} and name.startswith(("截屏", "截图", "屏幕截图", "screenshot")):
        return "图片/截图"
    if ext == ".svg":
        return "图片/设计"
    if ext in {".jpg", ".jpeg", ".png", ".gif", ".heic", ".webp"}:
        return "图片"
    if ext in {".mp4", ".mov", ".mp3", ".m4a", ".wav"}:
        return "音视频"
    if ext in {".dmg", ".pkg", ".zip", ".gz", ".tar", ".rar", ".7z"}:
        return "安装包和压缩包"
    if ext in {".pdf", ".xlsx", ".xls", ".csv", ".docx"} and any(
        word in name for word in ("账单", "invoice", "发票", "行程单", "合同", "预算", "订单")
    ):
        return "票据财务"
    if ext in {".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".md"}:
        return "文档"
    return "其他"


def free_path(path, taken=()):
    """返回一个没被占用的名字，重名就加 (2)、(3)……"""
    candidate, n = path, 2
    while os.path.lexists(candidate) or str(candidate).lower() in taken:
        candidate = path.with_name(f"{path.stem} ({n}){path.suffix}")
        n += 1
    return candidate


def make_plan(root):
    files, skipped = [], []
    for p in sorted(root.iterdir()):
        if p.is_symlink():
            skipped.append((p.name, "快捷方式/链接"))
        elif p.is_dir():
            skipped.append((p.name + "/", "已有的文件夹"))
        elif p.name.startswith("."):
            skipped.append((p.name, "隐藏文件"))
        elif p.suffix.lower() in PARTIAL:
            skipped.append((p.name, "还没下载完"))
        elif p.name.startswith("整理清单") or p.resolve() == Path(__file__).resolve():
            skipped.append((p.name, "本工具的文件"))
        else:
            files.append(p)

    # 内容完全一样的文件：名字不带 (1) 的那份优先保留
    first_with, duplicate_of = {}, {}
    for p in sorted(files, key=lambda p: (bool(NUMBERED.search(p.stem)), len(p.name), p.name)):
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if digest in first_with:
            duplicate_of[p] = first_with[digest]
        else:
            first_with[digest] = p

    plan, taken = [], set()
    for p in files:
        folder = DUP_DIR if p in duplicate_of else category(p)
        dest = free_path(root / folder / p.name, taken)
        taken.add(str(dest).lower())
        note = f"和 {duplicate_of[p].name} 内容一样" if p in duplicate_of else ""
        if dest.name != p.name:
            note = (note + "；" if note else "") + "重名，已加编号"
        plan.append((p, dest, note))
    return plan, skipped


def show(root, plan, skipped):
    folders = {}
    for src, dest, note in plan:
        folders.setdefault(dest.parent.relative_to(root).as_posix(), []).append((src, dest, note))
    for folder in sorted(folders):
        print(f"\n【{folder}】{len(folders[folder])} 个")
        for src, dest, note in folders[folder]:
            renamed = f" → {dest.name}" if dest.name != src.name else ""
            print(f"  {src.name}{renamed}" + (f"   ({note})" if note else ""))
    print(f"\n【不动】{len(skipped)} 项")
    for name, why in skipped:
        print(f"  {name}   ({why})")
    print(f"\n合计要移动 {len(plan)} 个文件。")


def go(root, plan):
    # 先确认目标文件夹都能用，免得移到一半停下
    for _, dest, _ in plan:
        for d in dest.parents:
            if d == root:
                break
            if d.is_symlink() or (d.exists() and not d.is_dir()):
                sys.exit(f"{d} 不是普通文件夹，什么都没移动。")
    if not plan:
        print("没有要移动的文件。")
        return

    log = root / LOG_NAME
    new = not log.exists()
    with log.open("a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)

        def record(*row):
            writer.writerow(row)
            f.flush()  # 中途中断也能撤销

        if new:
            record("操作", "原位置", "新位置")
        for src, dest, _ in plan:
            missing = [d for d in dest.parents if d != root and root in d.parents and not d.exists()]
            for d in reversed(missing):
                record("新建文件夹", "", d.relative_to(root).as_posix())
                d.mkdir()
            dest = free_path(dest)  # 移动前再查一次，绝不覆盖
            record("移动", src.relative_to(root).as_posix(), dest.relative_to(root).as_posix())
            src.rename(dest)
    print(f"\n已移动 {len(plan)} 个文件，清单在 {log}")


def undo(root):
    log = root / LOG_NAME
    if not log.exists():
        sys.exit("没有找到整理清单，没有可撤销的内容。")
    with log.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    restored, problems = 0, []
    for row in reversed(rows):
        if row["操作"] != "移动":
            continue
        src, dest = root / row["原位置"], root / row["新位置"]
        if os.path.lexists(dest):
            back = free_path(src)
            dest.rename(back)
            restored += 1
            if back != src:
                problems.append(f"{row['原位置']} 的原名已被占用，放回为 {back.name}")
        elif not os.path.lexists(src):
            problems.append(f"找不到 {row['新位置']}（整理后被移走或改名了？）")

    # 只收掉本工具新建、而且已经空了的文件夹
    for row in reversed(rows):
        if row["操作"] == "新建文件夹":
            try:
                (root / row["新位置"]).rmdir()
            except OSError:
                pass  # 里面还有东西就留着

    done = free_path(root / "整理清单-已撤销.csv")
    log.rename(done)
    print(f"放回了 {restored} 个文件。清单改名为 {done.name}")
    for p in problems:
        print("注意：" + p)


def main():
    parser = argparse.ArgumentParser(description="整理下载文件夹（默认只预览）")
    parser.add_argument("folder", nargs="?", default=Path(__file__).resolve().parent / "Downloads-copy")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--go", action="store_true", help="真的移动")
    mode.add_argument("--undo", action="store_true", help="全部放回原处")
    args = parser.parse_args()

    root = Path(args.folder).resolve()
    if not root.is_dir():
        sys.exit(f"找不到文件夹：{root}")
    if args.undo:
        undo(root)
        return
    plan, skipped = make_plan(root)
    show(root, plan, skipped)
    if args.go:
        go(root, plan)
    else:
        print("这只是预览，什么都没动。确认后加 --go 执行。")


if __name__ == "__main__":
    main()
