# Title
从零做企业级 Agent 第 10 集：失败处理｜进程被杀了，任务怎么接着跑

# Description
Agent 做到一半，进程被 kill -9 了，任务能接着做吗？我们真的杀了 10 次，看恢复和重发的差别。
超时、重试加退避、检查点、恢复，一个个讲清楚，再看官方文档、我们的代码、假模型检查和真实运行。

00:00 开场
00:19 问题
00:50 先把词讲清楚
01:44 系统架构
02:13 官方文档怎么说
03:05 代码和测法
04:22 假模型检查
05:19 真实模型运行
06:42 几个坑
07:11 还没做到
07:39 结尾

代码、测试和运行记录（ep10 目录）：github.com/HAIYANG8625Coder/build-an-enterprise-class-agent
第 9 集：https://youtu.be/QGHPsMmW2-E

评论区告诉我：你的 Agent 做到一半被杀了，用户看到什么？接着做，还是从头来？

#AIAgent #企业级Agent #从零做Agent
Series 2, episode 10: failure handling for an agent service. A checkpoint after every step, a resume endpoint, three timeouts. We kill the engine with kill -9 mid-task: resume and resend both finished 5 of 5, and 5 trials cannot show how much resume saves.

# Tags
AI Agent, 企业级 Agent, 从零做 Agent, 失败处理, 断点续跑, retry, timeout, checkpoint, resume, backoff, Claude Code, Python, DeepSeek, enterprise AI agent
