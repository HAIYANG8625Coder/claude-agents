"""python3 texts.py -> the post texts of the series in x-assistant/ (drafts). Prompts come from prompts.json, so they are the tested ones."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(H, "../../../x-assistant")
P = {n: [p for p in json.load(open(f"{H}/{d}/prompts.json")) if p[0] != "@"] for n, d in ((1, "topic1-lease"), (2, "topic2-cv"), (3, "topic3-charges"))}
CL = "配音是我自己的 AI 克隆声音。"
WHERE = "我用的是 Claude，它不是每个地区都能用；你手边能读文件的 AI 也可以试。"
E = {
 1: dict(
  t="租房合同签字前，先问AI这三句", yt="租房合同签字前，先问 AI 这三句｜看懂条款，找出对你不利的地方",
  body="""清洁、维修要扣你多少押金，房东一个人说了算。这份示例合同里，真有这么一句英文。

这样的坑，里面一共有五个。我用三句话让 AI 找了出来：

1️⃣ 先看懂：用大白话讲，每一条都附上合同原句
2️⃣ 找问题：哪些对我不利，可能亏多少，再写一条消息请房东改
3️⃣ 让它检查：引用的原句真的有吗？有什么保护条款没写？

最贵的一条是提前退租。两年合同，月租 3,200 新币，住满一年就搬走，按字面还要付 38,400 房租，6,400 押金也没了，一共 44,800。真要赔多少，得看法律怎么判断。

💡 别照单全收。同样的话我问了两遍，它排的顺序不一样，第二遍写给房东的消息就没提乱扣押金。改哪几条，自己定。

📌 上传之前，姓名、证件号、地址、电话先遮掉。在新加坡租房，可以拿房地产代理理事会（CEA）的免费合同模板对着看。""",
  note="说清楚：合同是我编的，结果来自两次真实运行，你的结果会不同。AI 说的不算法律意见，金额大或者拿不准，就问律师。",
  q="你租房时踩过什么坑？", tags="#租房 #租房合同 #新加坡租房 #AI工具 #小白教程", first="（换成你自己的合同；如果你是房东，把“租客”改掉）",
  s="押金扣多少，房东一个人说了算？", sy="押金扣多少，房东一个人说了算？签字前先问 AI 三句 #Shorts",
  sb="""示例合同里有一句英文：清洁、维修要扣多少押金，房东一个人说了算。

还有一条更贵：两年合同，住满一年就搬走，按字面要付 44,800 新币。

签字前，让 AI 做三件事：
1️⃣ 用大白话讲，附上合同原句
2️⃣ 找出对你不利的地方，算算可能亏多少
3️⃣ 重新读一遍，检查自己引用的原句

💡 排名只能参考。同样的话问两遍，顺序就不一样。""",
  en="A beginner lesson in Chinese: three messages to ask an AI before you sign a rental contract. Not legal advice.",
  yq="#租房 #AI工具 #小白教程", yt_tags="租房合同, 租房, 新加坡租房, 押金, 提前退租, AI 看合同, AI 工具, 小白教程, Claude, Claude 教程, tenancy agreement, rental contract"),
 2: dict(
  t="简历投了没回音？对着职位改一遍", yt="简历投了没回音？对着职位改一遍｜三句话，不编一个字",
  body="""改之前：用 Excel 整理数据。
改之后：每周五将三个部门提交的费用表合并为总表（用 VLOOKUP 对应部门编号），交财务主管。

同一个人，同一件事，没有编任何东西。

直接说“帮我把简历写得更亮眼”，我试了两遍，它没乱编，可“数据整理”还是“数据整理”，因为它不知道你到底做过什么。所以分三句：

1️⃣ 先对照：职位要求和简历一条一条对
2️⃣ 让它问你：先问五个问题，回答完再改。不许加数字，不许把“参与”写成“负责”
3️⃣ 查依据：每个新句子，依据是你说的哪句话？没有就标红

💡 第三句很有用。有一遍它给自己标了红：“采购”这个词，小满没说过，是它概括的。面试一追问，可能就答不上来。

📌 小满是我编的例子。没学过的，就别写。上传之前，姓名、电话、地址先删掉。""",
  note="说清楚：小满和职位都是我编的，回答也是我替小满写的；结果来自真实运行，你的结果会不同。",
  q="你简历上哪一句最难写？", tags="#简历 #求职 #找工作 #AI工具 #小白教程", first="（先把职位要求和你的简历一起发给它）",
  s="同一件事，简历写法差这么多", sy="同一件事，简历的两种写法，你会想面试哪一份？ #Shorts",
  sb="""改之前：用 Excel 整理数据。
改之后：每周五将三个部门提交的费用表合并为总表（用 VLOOKUP 对应部门编号），交财务主管。

没有编任何东西，是它先问，我再答，问出来的。

1️⃣ 拿简历逐条对照职位
2️⃣ 让它先问五个问题，只能用你说过的事实
3️⃣ 每个改动都要有依据，没有的标红

💡 简历上每一句，面试时都要讲得出来。""",
  en="A beginner lesson in Chinese: three messages to match your CV to a job, using only facts you can explain in the interview.",
  yq="#简历 #求职 #小白教程", yt_tags="简历, 改简历, 求职, 找工作, 转行, AI 改简历, AI 工具, 小白教程, Claude, Claude 教程, resume, CV"),
 3: dict(
  t="钱花哪了？找出忘掉的自动扣费", yt="钱花哪了？三句话，找出忘掉的自动扣费",
  body="""健身房去一次，132 新币。示例账单里，三个月扣了 264，人只去了两次。

这种每月自动扣的钱，很容易忘。我把三个月、95 行账单交给 AI，说了三句话：

1️⃣ 找出来：所有重复出现的扣费，一年大约多少钱
2️⃣ 说你的情况：哪些还在用，哪些不用了，哪些不认得
3️⃣ 对账：把账单原文一笔一笔列出来，再加一遍

它找出五个每月固定扣的，一年 1,678 新币。健身房和音乐取消掉，一年大约省 1,188。健身房可能有解约费，先看合同。

💡 第二句别省。我第一次没说自己的情况，“可以取消”那一栏它一个都没填：它看得到你付了钱，看不到你用没用。

📌 只看三个月，一年扣一次的钱会看漏，最好再翻翻过去一年的账单。不认得的扣费，先问家人；没人开过，马上联系银行。上传之前，姓名、卡号、地址先删掉。""",
  note="说清楚：账单和商家都是我编的，结果来自真实运行，总数我核对过；你的结果会不同。",
  q="你查出来，最冤枉的一笔是什么？", tags="#省钱 #账单 #自动续费 #AI工具 #小白教程", first="（第二句换成你自己的情况）",
  s="健身房去一次，132新币？", sy="健身房去一次，132 新币？三句话查出忘掉的自动扣费 #Shorts",
  sb="""三个月扣了 264 新币，人只去了两次。

我把示例账单交给 AI，说了三句话：
1️⃣ 找出所有重复出现的扣费
2️⃣ 告诉它哪些还在用，哪些不用了
3️⃣ 让它把账单原文列出来，再加一遍

五个自动扣费，一年 1,678 新币。取消两个，一年大约省 1,188。健身房可能有解约费，先看合同。

💡 不认得的扣费，先问家人；没人开过，马上联系银行。""",
  en="A beginner lesson in Chinese: three messages to find the subscriptions you forgot in your bank or card statements.",
  yq="#省钱 #AI工具 #小白教程", yt_tags="自动扣费, 自动续费, 省钱, 账单, 信用卡账单, 订阅, AI 工具, 小白教程, Claude, Claude 教程, subscriptions, budgeting"),
}
def w(name, text): open(os.path.join(X, name), "w").write(text.strip() + "\n")
for n, e in E.items():
    nums = [f"{c} {p}" for c, p in zip("①②③", P[n])]
    pin = f"# 置顶评论\n三句话原文，复制就能用。{e['first']}\n\n" + "\n\n".join(nums)
    w(f"xhs-everyday{n}-post.md", f"# 标题\n{e['t']}\n\n# 正文\n{e['body']}\n\n{e['note']}{CL}\n\n三句话的原文在评论区。{WHERE}\n\n{e['q']}\n\n{e['tags']}\n\n{pin}")
    w(f"xhs-everyday{n}-short-post.md", f"# 标题\n{e['s']}\n\n# 正文\n{e['sb']}\n\n{e['note']}{CL}\n\n三句话的原文在评论区。完整教程在我主页：{e['t']}\n\n{e['q']}\n\n{e['tags']}\n\n{pin}")
    ps = "三句话原文：" + e["first"] + "\n" + "\n".join(nums); plain = e["body"].replace("1️⃣", "1.").replace("2️⃣", "2.").replace("3️⃣", "3.").replace("💡 ", "").replace("📌 ", ""); sp = e["sb"].replace("1️⃣", "1.").replace("2️⃣", "2.").replace("3️⃣", "3.").replace("💡 ", "")
    w(f"yt-everyday{n}-post.md", f"# Title\n{e['yt']}\n\n# Description\n{plain}\n\nTODO：配音做好后，在这里填章节时间\n\n{ps}\n\n{e['note']}{WHERE}{CL}\n\n{e['q']}写在评论里。\n\n{e['yq']}\n{e['en']}\n\n# Tags\n{e['yt_tags']}")
    w(f"yt-everyday{n}-short-post.md", f"# Title\n{e['sy']}\n\n# Description\n{sp}\n\n{ps}\n\n完整教程：TODO 上线后填链接\n\n{e['note']}{CL}\n\n{e['yq']}\n{e['en']}\n\n# Tags\n{e['yt_tags']}")
