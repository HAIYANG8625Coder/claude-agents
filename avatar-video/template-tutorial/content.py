"""Words and pictures of ONE video. One clause = one caption = one movement on screen.

scene = (chapter, title, [clauses], picture) or (..., picture, marks).  chapter 0 = the opening, 1.. = the chapters in CH.
picture = (name, arguments...); a number at the end of an item is the clause that brings it in (0 = first).
Openings: tidy (files fly into folders), openclip (a real recording), hook (two lines of text, only if nothing can move)
Pictures (build.py): map chat cards vs rows files term code tree flow seq clip html end   |   16:9 only: loop
scene may end with marks, which work on any item already on the card:
  [("hl", words on it, clause), ("ring", words, clause), ("focus", words, clause)]   hl = yellow, ring = red frame,
  focus = the other items fade until the next focus; ("focus", None, clause) brings them back.
This file is EXAMPLE content (it reports no real run). Replace all of it."""
FORMAT = "16:9"                       # "16:9" = full lesson, "9:16" = short
TITLE = "示例：先看，再动手"
CH = ["", "先看", "再动手"]             # chapter names for the bar; CH[0] stays empty
SAY_AS = {"行代码": "航代码"}           # what the voice should read instead; captions keep the left side
S = [
 (0, "", ["一个乱文件夹，", "自己变整齐。"], ("tidy", [("截图 1.png", "图片"), ("截图 2.png", "图片"), ("猫.jpg", "图片"), ("合同.pdf", "文档"),
   ("会议纪要.docx", "文档"), ("发票.pdf", "文档"), ("预算.xlsx", "表格"), ("名单.csv", "表格"), ("旧安装包.dmg", "安装包")], "你也可以", 1, "示例文件")),
 (0, "今天两关", ["今天两关。", "第一关，先看。", "第二关，再动手。"], ("map", ["👀", "🛠️"])),
 (1, "第一句话：先别动", ["很多人第一句会说：帮我整理。", "我说的是：先别动，看一看。", "看清楚了，再决定。"],
  ("chat", [("bad", "帮我整理一下", 0), ("me", "先别动任何文件，看一看", 1), ("note", "先看，再动手", 2)]),
  [("focus", "先别动任何文件", 1), ("focus", None, 2)]),
 (1, "谁负责什么", ["模型负责想，", "工具负责做，", "一圈一圈，直到做完。"],
  ("loop", ("模型", "负责想", 0), ("工具", "负责做", 1), ("叫工具", 1), ("还结果", 2), ("直到做完", 2))),
 (2, "两条规矩", ["第二关，讲清楚两条规矩。", "先预览，我同意才动。", "不删除，也不覆盖。"],
  ("rows", [("① 先预览", "我同意，才移动", 1), ("② 不删除", "重名就加编号", 2)])),
 (2, "", ["你最想让它帮你做什么？", "下一集见。"], ("end", "你最想让它帮你做什么？", "下一集的题目", 1)),
]
