# Title
从零做企业级 Agent 第 11 集：人工审批｜没人守在终端前，谁来点同意

# Description
Agent 要改配置文件，没人守在终端前，谁来点“同意”？这一集把“问人”做成一个办法：请求发到手机，人点同意或拒绝，没人答就当拒绝。
先讲清楚审批、请求编号、超时、谁有资格答，再看官方文档、我们的代码、假模型检查和 15 次真实运行。

00:00 开场
00:35 问题
01:11 先把词讲清楚
01:50 系统架构
02:25 官方文档怎么说
03:32 代码和测法
04:37 假模型检查
05:22 真实模型运行
07:26 几个坑
08:30 还没做到
09:07 结尾

代码、测试和运行记录（ep11 目录）：github.com/HAIYANG8625Coder/build-an-enterprise-class-agent
第 10 集：https://youtu.be/vmc4x8lSEPQ

评论区告诉我：你的 Agent 半夜要改一个配置，你希望手机上看到什么？一行“运行 shell 命令”，还是那条真正的命令？

#AIAgent #企业级Agent #从零做Agent
Series 2, episode 11: human approval for an agent service. Each request gets an id, only the session owner can answer, no answer means deny. 15 real DeepSeek runs: approve 5 of 5 finished, deny 0 of 5 changed the rate, silence 0 of 5.

# Tags
AI Agent, 企业级 Agent, 从零做 Agent, 人工审批, human in the loop, approval, timeout, Claude Code, Python, DeepSeek, enterprise AI agent
