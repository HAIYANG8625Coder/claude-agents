# Title
从零做企业级 Agent 第 13 集：数据｜存了什么、存多久、谁能读

# Description
Agent 上线以后，数据留在哪里，留多久，谁能读？最后一集，我用一个假密钥在真实模型上跑 5 次，看它最后到了哪里，再做清理，再给一页上线清单。
五个发现：密钥躺在对话文件里；同一份还发给了模型服务商；删旧日志会弄坏审计链；按样子脱敏有漏有误伤；删除一个人，审计行要留着。

00:00 开场
00:26 问题
00:44 先把词讲清楚
01:22 系统架构
02:13 官方文档怎么说
03:03 代码和测法
03:41 发现一、二：密钥去了哪里
04:44 发现三：审计链
05:38 发现四：脱敏
06:23 发现五：删除一个人
06:59 真实模型运行
08:04 几个坑
08:36 还没做到
09:10 一页上线清单
09:48 Claude Code 有、我们没有的
10:36 全系列收尾

代码、测试、运行记录和 CHECKLIST.md（ep13 目录）：github.com/HAIYANG8625Coder/build-an-enterprise-class-agent
第 12 集：https://youtu.be/g0nWG0HzOxQ

评论区告诉我：你的 Agent 上线之前，你会先清哪一份数据？

#AIAgent #企业级Agent #从零做Agent
Series 2, episode 13 (the last): what an agent service stores, for how long, and who can read it. Five findings, including a fake secret that sat in plain text in the saved conversation, and a retention sweep that must not break the audit hash chain. 5 real DeepSeek runs, 31 tests, a one-page checklist.

# Tags
AI Agent, 企业级 Agent, 从零做 Agent, 数据保留, 脱敏, 审计日志, 隐私, Claude Code, Python, DeepSeek, enterprise AI agent, data retention
