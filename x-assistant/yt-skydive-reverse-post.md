# Title
工程解读 05：Skydive 逆向｜安装包里藏着什么，快在哪

# Description
OpenAI Skydive 被开发者拆开了：每一步反应快 26 倍，整个任务却只快约 5.5 倍。这期看逆向文章怎么解释这个差别。

内容来自公众号深思圈 12 月 17 日的文章，作者是一位社区开发者，用静态分析拆了安装包。OpenAI 没有公布这些实现细节，所以视频里每个说法都标了来源：文章说的、OpenAI 公布的，还是作者自己估的。我没有上手测。

00:00 开场
00:24 信息来源：谁拆的，能拆到什么
01:19 架构：三个进程
02:52 一次点击：视频通话、时间戳、命令边生成边执行
04:03 速度真相：26 倍和 5.5 倍
05:11 鼠标与安全
06:21 代价：额度和每小时成本
07:25 复刻与补充上一期
08:59 合起来
09:20 我的看法和结尾问题

来源：
公众号深思圈《逆向 Skydive 背后的技术实现》 https://mp.weixin.qq.com/s/Ap17VdjKzntVR7wvY_ws9Q
Meet Skydive https://openai.com/index/meet-skydive/
System card 附录 https://deploymentsafety.openai.com/gpt-6-1-terra/skydive
帮助文档 https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac
上一期 https://youtu.be/YRPZQqmcmG0

Reverse engineering OpenAI Skydive: what the install package shows, and why 26x faster per step is only 5.5x faster per task (in Chinese).

#OpenAI #Skydive #AIAgent

# Tags
OpenAI,Skydive,逆向工程,computer use,AI Agent,ChatGPT,WebRTC,system card,OSWorld,工程解读,
