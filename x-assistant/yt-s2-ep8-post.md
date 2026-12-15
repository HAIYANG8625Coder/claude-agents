# Title
从零做企业级 Agent 第 8 集：成本控制｜一天最多花多少钱

# Description
一个任务跑偏了，会花多少钱？真实运行里，它 10 次调用后被拦下，花了 1.69 美分，没有超过 2 美分的上限。
token、价格表、每日上限、预占，一个个讲清楚，再看官方文档、我们的代码、假模型检查和 18 次真实模型运行。

00:00 开场
00:25 问题
00:53 先把词讲清楚
01:44 系统架构
02:14 官方文档怎么说
03:08 代码和测法
05:07 假模型检查
05:55 真实模型运行
07:12 几个坑
07:52 代价
08:17 还没挡住
08:58 结尾

代码、测试和运行记录（ep08 目录）：github.com/HAIYANG8625Coder/build-an-enterprise-class-agent
第 7 集：https://youtu.be/UzZ9zwvulD0

评论区告诉我：你的 Agent，一天最多能花多少钱？谁来设？

#AIAgent #企业级Agent #从零做Agent
Series 2, episode 8: a daily cost cap per user. The proxy holds the worst case before each model call, settles the real cost after, and refuses a call that would cross the cap. 18 real runs, 0 over the cap.

# Tags
AI Agent, 企业级 Agent, 从零做 Agent, 成本控制, cost control, token 预算, budget cap, Agent 安全, Claude Code, Python, DeepSeek, enterprise AI agent, LLM cost
