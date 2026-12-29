"""Words and pictures of ONE video in the bun style. This is EXAMPLE content and reports no real run: replace all of it.
shot = dict(lines=[...], scene=(name, arguments..., {named arguments}), music="<name in music-library/tunes.json>", bg=, enter="up|side|iris")
lines: one clause = one caption = one movement, at most 22 characters; <b> = the key word (yellow).
clause numbers in a scene start at 0 inside each shot. music only where the section changes. The menu and its rules: scenes.py."""
FORMAT = "9:16"          # "9:16" = phone (Xiaohongshu, Shorts), "16:9" = YouTube. Same words and scenes for both.
TITLE = "让 AI 改文件之前，先做这一步"
SAY_AS = {"CLAUDE.md": "Claude点M D", "行代码": "航代码"}      # what the voice reads instead of what the caption shows
SHOTS = [
 dict(music="clean", lines=["让 AI 改文件，我<b>不怕改坏</b>", "因为我先做了<b>一件小事</b>"], scene=("say", [("① 先复制", 1), ("② 再动手", 1, "一件小事")])),
 dict(lines=["很多人直接说：<b>帮我改</b>", "改成什么样，它<b>只能猜</b>"], scene=("guess", "你想要的", ("改名字？", "删旧的？", "挪位置？"))),
 dict(music="beat", lines=["我会<b>多说两句</b>", "先<b>复制一份</b>", "再<b>给我看计划</b>"],
      scene=("prompt", "示例 · 你可以这样说", "帮我整理这个文件夹。先复制一份，只改复制的那份。先给我看计划，我同意了再动手。", [("先复制一份，只改复制的那份。", 1), ("先给我看计划，我同意了再动手。", 2)], {"tags": [("有后路", 1), ("有预览", 2)]})),
 dict(lines=["它给计划，你点头，<b>再开始</b>"], scene=("deal", "计划我看过了，开始吧")),
 dict(music="friendly", lines=["做完，还要<b>自己看一遍</b>", "打开几个文件，<b>对一对</b>"], scene=("look", ("它说做好了", 0), ("你来检查", 0, "自己看"))),
 dict(music="beat", lines=["<b>三步</b>，截图收藏", "先<b>复制</b>一份", "先看<b>计划</b>", "最后<b>自己检查</b>"], scene=("recap", "三步，截图收藏", ["先复制一份", "先看计划，再点头", "做完，自己检查"])),
 dict(lines=["你最怕 AI <b>改坏什么</b>？"], scene=("end", "你最怕 AI 改坏什么？", "评论区告诉我")),
]
