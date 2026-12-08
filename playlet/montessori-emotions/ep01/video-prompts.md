# 第 1 集视频提示词（Seedance 2.0，16:9，15 秒/段）

语言：普通话（2026-12-06 先做普通话版）。情绪歌不在视频里生成，剪辑时另外配。

## 参考图顺序（每段都一样）

1. 本段黑白故事板 `storyboard/Sxx.png`（只用来定镜头）
2. 画风参考 `style-tests/A-watercolor-keyframe.png`
3. 起：本段出场角色的设定图，最后是场景图

## 通用开头（每段提示词都带）

> Image 1 is a black-and-white storyboard: use it ONLY for shot order, framing and camera angles; never show the storyboard sheet, panel borders or numbers. Image 2 sets the look: warm gouache and colored-pencil children's picture-book illustration … not 3D, not photoreal. Later images are character sheets and locations: keep faces, hair and clothes exactly as drawn … No background music. No subtitles, no on-screen text …

## 每段台词

| 段 | 台词（格） |
|---|---|
| S01 | 无。木块轻碰声、孩子们轻声说话 |
| S02 | 格 6 豆豆（小声，开心）："最高的塔……成功了！" |
| S03 | 无。篮子轻碰、积木哗啦倒下，然后安静 |
| S04 | 格 6 豆豆（大喊）："你弄倒了！！" |
| S05 | 无台词。米粒哭声 |
| S06 | 无台词。教室安静下来 |
| S07 | 格 5 林老师："豆豆，你的塔倒了，你看起来非常生气。" |
| S08 | 格 1 豆豆（哭腔）："我搭了好久好久！" 格 2–3 林老师："嗯，一下子倒了，真的会很生气。生气没关系，可是推人不可以。" 格 4 林老师："去安静角待一会儿，好吗？" |
| S09 | 格 2 安安："闻一朵花……" 格 3 安安："吹一根蜡烛……" |
| S10 | 格 3 豆豆："米粒，我推了你，对不起。你疼吗？" 格 5 米粒："我也不是故意的。" |
| S11 | 格 1 豆豆："那……我们一起再搭一个？" 格 2 米粒："好！" |
| S12 | 格 1 豆豆："你生过气吗？我们一起试试！" 格 2 "伸出手，这是一朵花……" 格 4 "呼——吹蜡烛！" 格 6 "下次见！" |

声音：豆豆 4 岁男孩奶声奶气；米粒 3 岁女孩细小软；安安 6 岁女孩清亮温和；林老师 30 岁女声，温柔、慢。

## 粗剪（2026-12-06）

- `ep01-rough-zh-1080p.mp4`（3:21，约 45 MB）和 `ep01-rough-zh-720p.mp4`。Buzzy 沙盒 /workspace/ep01/build.sh，各段文件名见 clips/tasks.txt。
- S09、S12 重做过一次：第一次 Seedance 把"吹蜡烛"画成了孩子手里拿着点燃的真蜡烛，S12 还出现了两个豆豆。提示词里要写明"只用手指假装，没有真蜡烛、没有火、手里没有东西"。
- S06 剪掉了第 2 格（2.5–5 秒，出现一个戴帽子的陌生男孩）。
- 情绪歌（ElevenLabs music_v2，22 秒）只放在片尾，配 S12 孩子围圈的慢动作。
- 还没做：情绪歌在 S09 的第一次出现、字幕、片头标题卡、全片轻背景音乐。

## 成片（2026-12-06）

- `ep01-final-zh.mp4`：16:9，3:24，约 43 MB。3 秒片头标题卡（assets/title-ep01.png）+ 12 段 + 22 秒情绪歌片尾（配 S11 两人重新搭塔的慢动作）。中文字幕已烧入（文泉驿正黑），全片轻背景音乐（ElevenLabs music_v2，190 秒，人声处自动压低），响度 -16 LUFS。
- 情绪歌在 S09 安静角出现第一次（歌的后两句，叠在豆豆深呼吸的画面上），片尾完整唱一遍。
- `ep01-vertical-60s-zh.mp4`：9:16，61 秒，约 17 MB，抖音/小红书/Shorts 用。顺序：S04 大喊（开头钩子）→ S03 塔倒 → S05 → S07 → S08 → S09（含歌）→ S10 道歉。上方标题"孩子一生气就推人？蒙氏老师这样做"，下方字幕，响度 -14 LUFS。
- 沙盒脚本：/workspace/ep01/finish.py（字幕时间表、竖版剪辑点），build.sh。
- Buzzy 导出超过约 50 MB 会被截断（60 MB 的文件只传上去 10 MB），成片码率要控制在 45 MB 以内，下载后核对文件大小。
