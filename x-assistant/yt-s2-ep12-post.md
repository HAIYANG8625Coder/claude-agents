# Title
从零做企业级 Agent 第 12 集：部署｜搬进容器以后，哪几道墙还在

# Description
Agent 搬进 Docker 容器，前面几集搭的墙还在吗？这一集把整套系统放进三个容器、两张网，再用引擎自己的身份，从里面一道一道去试。
结果：丢了两道，一道在引擎和服务之间，一道在公司和公司之间。四个发现，加 10 次真实运行（5 次改税率，5 次杀掉容器再续上）。

00:00 开场
00:22 问题
00:39 先把词讲清楚
01:22 系统架构
02:09 官方文档怎么说
02:56 代码和测法
03:34 发现一：前门
03:59 发现二：两个用户
05:01 发现三：密钥文件
05:44 发现四：租户倒退
06:40 真实模型运行
08:01 几个坑
08:49 还没做到
09:31 结尾

代码、测试和运行记录（ep12 目录）：github.com/HAIYANG8625Coder/build-an-enterprise-class-agent
第 11 集：https://youtu.be/2NXTV025O0g

评论区告诉我：你的 Agent 上线之前，你会先试哪一道墙？

#AIAgent #企业级Agent #从零做Agent
Series 2, episode 12: deploying an agent service in containers. Four findings from testing as the engine's own user: a front door, two users, the key file, and tenant isolation that went backwards. 10 real DeepSeek runs: 5 of 5 finished through the full stack, 5 of 5 resumed after the container was killed.

# Tags
AI Agent, 企业级 Agent, 从零做 Agent, 部署, Docker, Docker Compose, container security, sandbox, Claude Code, Python, DeepSeek, enterprise AI agent
