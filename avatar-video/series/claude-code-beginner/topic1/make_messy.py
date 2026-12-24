"""Make a messy sample Downloads folder. All names and contents are invented.
    python3 make_messy.py <target folder>      (the folder must not exist)"""
import datetime, os, struct, sys, zlib

def png(w, h, rgb):
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress((b"\0" + bytes(rgb) * w) * h)) + chunk(b"IEND", b""))

F = [  # name, days ago, content (None = short text naming the sample)
 ("截屏2026-12-01 09.12.33.png", 23, png(320, 200, (90, 140, 200))), ("截屏2026-12-03 18.40.02.png", 21, png(320, 200, (200, 120, 90))),
 ("截屏2026-12-11 22.05.47.png", 13, png(320, 200, (120, 180, 110))), ("Screenshot 2026-11-28 at 10.02.11.png", 26, png(320, 200, (150, 150, 60))),
 ("IMG_2041.JPG", 40, None), ("IMG_2042.JPG", 40, None), ("IMG_2042 (1).JPG", 39, "sample: IMG_2042.JPG\n"), ("猫咪.heic", 60, None),
 ("logo-final.svg", 33, "<svg xmlns='http://www.w3.org/2000/svg'/>\n"), ("logo-final-v2-真的最终版.svg", 31, "<svg xmlns='http://www.w3.org/2000/svg' width='9'/>\n"),
 ("电费账单-11月.pdf", 20, None), ("电费账单-10月.pdf", 51, None), ("invoice_0093.pdf", 18, None), ("invoice_0093 (1).pdf", 18, "sample: invoice_0093.pdf\n"),
 ("租房合同.pdf", 90, None), ("机票行程单.pdf", 9, None), ("论文-attention.pdf", 70, None), ("会议纪要.docx", 7, None), ("会议纪要 (1).docx", 6, "newer version, different content\n"),
 ("简历-2026.docx", 15, None), ("读书笔记.md", 12, "# 读书笔记\n"), ("todo.txt", 3, "买牛奶\n"), ("年终汇报.pptx", 4, None), ("预算表.xlsx", 5, None), ("订单导出.csv", 5, "id,amount\n1,20\n2,35\n"),
 ("Installer-1.2.dmg", 80, None), ("Installer-1.3.dmg", 44, None), ("fonts.zip", 65, None), ("素材包.zip", 30, None), ("backup.tar.gz", 100, None),
 ("podcast-ep12.mp3", 25, None), ("生日视频.mov", 48, None), ("screen-recording.mp4", 8, None),
 ("test.py", 14, "print('hi')\n"), ("data.json", 14, "{}\n"), ("下载", 77, "no extension\n"), ("movie.mp4.crdownload", 0, "half downloaded\n"), (".DS_Store", 1, "hidden\n"),
 ("旧项目/README.md", 120, "# 旧项目\n"), ("旧项目/main.py", 120, "print('old')\n"),
 ("图片/IMG_2041.JPG", 200, "a different photo with the same name\n"),
]
root = sys.argv[1]; os.makedirs(root)
base = datetime.datetime(2026, 12, 24, 9, 0).timestamp()
for name, days, body in F:
    p = os.path.join(root, name); os.makedirs(os.path.dirname(p), exist_ok=True)
    if body is None: body = "sample: %s\n" % os.path.basename(name)
    with open(p, "wb") as f: f.write(body if isinstance(body, bytes) else body.encode())
    os.utime(p, (base - days * 86400,) * 2)
print(len(F), "files")
