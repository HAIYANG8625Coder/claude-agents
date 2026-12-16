# Title
工程解读 04：Skydive 原理｜OpenAI 的 AI 是怎么实时操作你电脑的

# Description
OpenAI Skydive 原理：同一个模型，看到目标到点下去，从 4.5 秒变成 0.18 秒（最快档，平均）。它改了三件事：怎么看、怎么听、怎么查。

这期从 computer use 是什么讲起，拆开视频流、audio token 和两级安全检查，算一算视频流要花多少 token，最后讲它的代价和没公布的数字。OpenAI 没公开的实现细节，视频里按通常做法解释并标了「示意」。我没有上手测，任务时间等数字来自 OpenAI 自测。

00:00 开场
00:24 AI 怎么用电脑
00:55 以前为什么慢
01:34 改动一：屏幕变成视频流
03:14 改动二：声音直接进模型
04:22 改动三：两级安全检查
05:58 效果和代价
06:56 合起来
07:11 结尾

来源：
Meet Skydive https://openai.com/index/meet-skydive/
System card 附录 https://deploymentsafety.openai.com/gpt-6-1-terra/skydive
帮助文档 https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac

How OpenAI Skydive works: video-stream computer use, audio tokens and real-time safety checks (in Chinese).

#OpenAI #Skydive #AIAgent

# Tags
OpenAI,Skydive,computer use,AI Agent,ChatGPT,GPT-6,system card,视频流,token,AI安全,工程解读
