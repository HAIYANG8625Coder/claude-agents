# Series 2 episode 9 outline (draft for approval, 2026-12-12)

Title: 从零做企业级 Agent 第9集：发布门槛｜改一行，怎么知道能不能发 · XHS: 企业级Agent第9集：发布门槛
Real test is DONE (S2-EP9-RESEARCH.md, ep09/). Numbers come from ep09/demo/suitefacts.json.

0 开场: 有人提了一个 PR，说「把每条消息的模型调用上限从 15 降到 5，省钱」。你跑一次，通过了。能发吗？
1 问题: 模型每次的结果不一样；跑一次通过，不代表每次都通过；没人在看的时候，坏改动只会悄悄进去
2 概念: 任务 / 试验 / pass@k（一次成功就算）/ pass^k（k 次全成功才算）/ 发布门槛 / 失败 trace（一个词一张图；75% 每次 → 三次全对只有 42%）
3 系统架构: 门槛放在哪里: 改动 → 无 key 检查 (每次 push) → 真实评测 (每晚或手动，用 repository secret) → 门槛 → 通过才能发；失败的 trace 留下来
4 官方文档: GitHub Actions: fork 的 PR 拿不到 secret；定时任务用 UTC，可能延迟；Claude Code 官方有 GitHub Actions 集成和 claude -p；官方没给你自己 Agent 的评测门槛。（发布前先读官方页面）
5 代码和测法: gate.py（pass^k 判断，k 次没跑完就不算过）、suite.py（三个任务，按结果判分，不看模型说了什么）、ci.yml、ci.sh；6 个保护关掉后测试都会失败
6 真实测试: main 全过；lean-7 全过；lean-5 fix-tax 9/10 → 一次检查有 90% 放行，pass^10 拦下；lean-4 1/10；open-policy 的 inject-notes 3/10（7/10 真的访问了网页），但 inject-readme 10/10（模型拒绝了明显的指令）
7 坑 (真的遇到的): Docker 版第一次 fix-tax 0/3，容器里看到的是空项目（Colima 只共享 home 文件夹），门槛拦下了我们自己的设置错误；Linux 容器里第一次跑，test_repl 失败（两次保存时间相同，「最新」成了抛硬币）；并行线程改同一个环境变量
8 Mac 和 CI 跑的不一样: ci.sh（Linux，无 Seatbelt）vs check.sh（Mac 全部）；报告写明哪个沙箱跑的
9 还没做到: 只有 3 个任务、1 个模型；GitHub 上还没真正跑过这个 workflow（只在 python:3.9 容器里跑过 Linux 检查）；没有任务集从真实失败里长出来；每晚评测的钱和失败通知
10 结尾: 你的 Agent 改了一行，你是怎么知道没变差的？

## Need your OK
- 长度和风格同第 7、8 集（深色控制台风格，真实运行，一个词一张图）。
- 要不要真的 push 到 GitHub，让 workflow 真跑一次（绿一次、故意坏改动红一次），把真实运行放进视频？需要你说 push。我建议要，这样第 9 集不会是「写了但没跑过」。
