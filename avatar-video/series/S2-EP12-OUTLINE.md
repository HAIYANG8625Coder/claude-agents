# Series 2 episode 12 outline (draft for approval, 2026-12-21)

Title: 从零做企业级 Agent 第12集：部署｜搬进容器以后，哪几道墙还在 · XHS: 企业级Agent第12集：部署
Research and a first real spike are DONE (S2-EP12-RESEARCH.md). STILL TO BUILD after your OK: one uid per tenant, the tests (no key) for the deploy, the real runs again, a kill-and-restart test. Every number on screen comes from demo/*facts.json.

0 开场: 前十一集都在一台 Mac 上跑，墙是 Seatbelt 搭的。真上线要放进容器。问题：搬家以后，哪几道墙还在，哪几道悄悄没了？
1 问题: 三个想当然：「放进 Docker 就安全了」「密钥放进文件就读不到」「网络隔离了就没法对外开端口」。这集一个一个试
2 概念: 镜像 image / 容器 container / compose 一个文件描述整套系统 / 内部网络（没有出口）/ 出口代理 egress proxy（只放行名单上的域名）/ 前门 gate / 只读根文件系统 / 能力 capability / 用户 uid
3 系统架构: 一张图。三个容器两张网：agentd（服务+密钥代理+引擎，只在内部网）→ egress（唯一能出去的，只放行 api.deepseek.com:443）→ 外网；gate 在两张网上，把 Mac 的 127.0.0.1:8700 转给服务
4 官方文档: Agent SDK 的 secure deployment 和 hosting：加固容器的参数、代理在边界外注入密钥并做域名白名单、「白名单里的域名，代理照样可以把数据送出去」、共享内核、每个 agent 约 1 GiB 内存 / 1 CPU、入口认证放在网关。我们做的是同一个思路的最小版
5 代码和测法: Dockerfile（镜像固定版本）、compose.yaml（只读根、去掉所有能力、内存和进程上限、配置全走环境变量）、egress/proxy.py（90 行）、gate.py（40 行）、provision.py（第一次建租户和用户）。怎么测：从引擎的身份在容器里做一遍「越狱清单」，每一项写 通过/被挡
6 一个一个发现 [真的遇到的，按顺序讲]: ① 内部网不能映射端口 → 要一个前门 ② 同一个用户时，命令能读密钥、数据库、审计日志、/proc/1/environ → 服务用 root（只留 SETUID 和 SETGID），引擎和命令用 uid 20001，再测：全部被挡 ③ Colima 上主机文件挂进去，模式 0600 也被别的用户读到（virtiofs 不管权限）→ 密钥改走服务进程的环境变量；真 Linux 服务器上文件模式是管用的 ④ 租户隔离倒退了：acme 的命令读到并写进 zed 的项目 → 每个租户一个 uid，再跑第六集的 16 个攻击
7 真实模型: 同一个「改税率」任务，通过整套 compose 跑 5 次（已有一轮 5/5，11 到 14 次调用，4 到 6 秒；租户修复后重跑再报数字）。再做一次「半路杀掉容器再启动再续跑」：第十集的恢复在容器里还管用吗？
8 坑 (真的遇到的): .sessions 目录被服务建成只有 root 能写，引擎写对话时 502；compose 的 :? 让连 logs 都报错，改成 .env 文件；docker exec 看到的是容器的环境，不是引擎的环境，所以检查必须走真实的 runner
9 还没做到: 没在真正的 Linux 服务器上测（Colima 是 Mac 里的一个 Linux 虚拟机）；容器共享内核，没用 gVisor；白名单域名也是一条外泄的路；TLS 不检查；前门没有 HTTPS；没有高可用
10 结尾: 下一集是最后一集：数据怎么保留和清理、日志里的密钥怎么抹掉、一页清单，以及「Claude Code 有、我们没有的东西」。问题：你的 Agent 上线前，你会先检查哪一道墙？

## Need your OK
- 方向：这一集讲「搬进容器后哪几道墙还在」，用四个真实发现带着走（前门、两个用户、密钥文件、租户倒退），而不是讲 Docker 入门。可以吗？
- 要多做的代码：每个租户一个 uid（修租户倒退）+ 检查 + 重跑真实测试 + 杀掉再续跑的测试。然后写稿和卡片，等你 OK 再配音。可以吗？
- 我自己的判断：不做 Kubernetes、不做 HTTPS 前门、不上 gVisor，只在「还没做到」里说。
