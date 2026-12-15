# Title
从零做企业级 Agent 第 9 集：发布门槛｜改一行，怎么知道能不能发

# Description
一个“省钱”的改动，只跑一次检查，十次里有九次会放行。每个任务跑十次、全对才算通过，它被拦下了。
任务、试验、评分器、pass@k 和 pass^k 一个个讲清楚，再看官方文档、我们的代码、假模型检查，和 150 次真实运行。

00:00 开场
00:26 问题
00:58 先把词讲清楚
02:07 系统架构
02:35 官方文档怎么说
03:28 代码和测法
04:54 假模型检查
05:24 真实模型运行
06:40 几个坑
07:56 两台机器
08:41 还没做到
09:18 结尾

代码、测试和运行记录（ep09 目录）：github.com/HAIYANG8625Coder/build-an-enterprise-class-agent
第 8 集：https://youtu.be/oFl6F9xF-to

评论区告诉我：你的 Agent 改了一行以后，你怎么知道没变差？

#AIAgent #企业级Agent #从零做Agent
Series 2, episode 9: a release gate for an agent. Each eval task runs 10 times and must pass every time (pass^k). 150 real runs on DeepSeek flash: the gate blocks a 5-turn cap, a 4-turn cap and an allow-all policy.

# Tags
AI Agent, 企业级 Agent, 从零做 Agent, 发布门槛, release gate, pass^k, pass@k, eval, Agent 评测, CI, GitHub Actions, Claude Code, Python, DeepSeek, enterprise AI agent
