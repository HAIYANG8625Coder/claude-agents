# Title
工程解读 03：Agent 上线流程｜Anthropic 驻场工程师的 5 阶段 13 步
# Description
Anthropic 12 月 7 日发的文章：驻场工程师（FDE）怎么把一个 agent 想法做到上线。原型几天就能做出来，上线却慢得多，这期按 13 步讲清楚，并把文章没有画图的地方，补成 6 张架构图。

00:00 开场：原型几天，上线为什么慢
00:43 先问：该不该做成 agent
02:10 准备好了吗：两道关和四个去处
02:59 发现与设计：需求文档和架构
04:12 平台和验收标准
05:34 原型和评测集 eval
07:10 爬山式优化 hillclimbing
08:08 生产环境和影子模式
08:53 上线签字、推出和维护
09:59 合起来
10:34 说明和留个问题

要点：
- 先排除 5 种别的办法，再过两道关：适合做 agent 吗？准备好开工了吗？
- 发现与设计：Agent 需求文档 7 部分，平台三块（MCP 服务器、运行环境、配套设施），验收标准 6 项，开工前书面定好
- 构建：第零天原型，用线上快照做评测集，hillclimbing 一轮轮优化，搭生产环境，影子模式
- 上线和维护：签字接近机械，指定负责人，每次改动都跑回归评测

说明：这是 Anthropic 自己的做法，文章没有给效果数字，图 6 的数字文章标明是示意。面向大型、受监管的企业。架构图是我按文章文字画的，已标“示意”。“和 FDE 岗位对得上”是我的判断，文章没有这么说。

原文：Anthropic, How Anthropic's engineers turn ideas into AI agents (Abby Sticha, 2026-12-07) https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents

English: A walkthrough of Anthropic's five-phase, 13-step process for taking an AI agent from idea to production, with six redrawn architecture diagrams.

#Agent #Anthropic #AI工程
# Tags
Agent,AI Agent,Anthropic,Claude,驻场工程师,FDE,Forward Deployed Engineer,AI工程,评测集,eval,hillclimbing,影子模式,MCP,企业AI,大模型,人工智能
