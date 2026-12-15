---
schema_version: 1
article_uid: bytedancetech:2026-12-08:8e2cd12c
account: bytedancetech
title: 从 Interoperable Context 看 AI Agent 演进：跨工具上下文底座该如何落地？
source_url: https://mp.weixin.qq.com/s?__biz=MzI1MzYzMjE0MQ%3D%3D&idx=1&mid=2247525158&sn=34fbd4652701d4389eac7587c9457c47
published_at: '2026-12-08T18:28:00+08:00'
collected_at: '2026-12-15T19:50:00+08:00'
archived_at: '2026-12-15T19:52:36+08:00'
author: ''
digest: ''
content_hash: sha256:1ed3213cfceb827a06b5105ca862685d9ca1f9f75997405d88cb506464f6243b
short_hash: 8e2cd12c
repost_of: null
---

![图片](https://wechat2rss.xlab.app/img-proxy/?k=ab5f289e&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fmmbiz_jpg%2FFGB4hYw9FedJeFEPjfuEqHlokxZO0Do1hGuGicAqwzsRul43evcGWqGcmCibyNGwwYgNe8WehxSDlhc7QibQiaSybpfnYJ5J1IXJUMgZHpG1xIw%2F0%3Fwx_fmt%3Djpeg)

12 月 7 日，OpenAI、微软、英伟达和 Notion 四家公司联合发布了一封公开信——Interoperable Context（可互操作的上下文）（[https://interoperable-context.org/letter）。](https://interoperable-context.org/letter）。)

信的核心观点非常清晰：随着 AI 工具与 Agent 快速演进，用户和团队在一个工具中积累的上下文（包括共享知识库、指令、技能、插件以及工作文档）不应被局限在单一产品内，而应依托 MCP、AGENTS.md、Agent Skills、Agent Plugins 等开放标准，在不同 Agent 之间顺畅复用。

Notion CEO Ivan Zhao 在 11 月的博客里给过一个数字：如今 Notion 中大约一半的页面由 AI Agent 创建。

公开信发布当天，Obsidian CEO Steph Ango 发布了 interoperable.md 作为回应，从“文件高于应用（File over app）”的角度主张，真正的互操作来自用户自己持有的开放文件格式。

两封信的出发点不同，但都指向同一件事：上下文（Context）正在成为多 Agent 时代的关键基础设施。

一、从协议共识到工程落地：跨 Agent 上下文面临的三道现实挑战

开放协议与格式标准为“多工具互通”铺好了路。OpenViking 是由火山引擎发起并开源的 AI Agent 上下文数据库。在它的实际开发中，我们已经原生支持了 MCP、Agent Skills 以及零依赖的 Agent Plugins 1.0 插件包，并接入了 Claude Code、Codex、Cursor、TRAE、OpenCode 等多个主流 Agent。

但在真实的多 Agent 协作场景中跑起来之后，我们发现光有连接协议还远远不够，工程落地时必须面对三个具体问题：

1. 上下文规模增长后，不能简单全量塞入模型窗口

当项目文档、历史会话和经验记录积累到数百份甚至更多时，直接把文件明细拼进上下文不仅会让 Token 消耗激增，还会稀释关键信息、拉低推理准确率。Agent 需要的是一种先看目录摘要、再按需读取原文的分层访问机制。

2.协议规范与“自动记忆流转”之间仍有空白

公开信同时指出，并非所有数据都需要互操作，对话历史、记忆、个性化等内部状态可以合理地保留在 Agent 或宿主平台内部；信里也提到，随着新的上下文类型出现，应考虑让它们同样可互操作。另一方面，以 Agent Plugins 1.0 为例，由于各客户端机制不同，规范目前暂未包含生命周期触发能力（hooks）。在实际研发与办公场景里，不少个人开发者和企业团队希望在自主可控、明确授权的前提下，也能把工作偏好、架构决策和排错经验带到下一个工具中复用。

3.团队协作与企业落地，需要清晰的隔离与权限治理

个人使用可以靠本地文件夹，但一旦进入团队协作——项目知识库需要多人共享、个人工作记忆需要相互隔离、敏感资料需要精细访问控制——就必须具备多租户隔离与目录级权限管理能力。

![图片](https://wechat2rss.xlab.app/img-proxy/?k=540adc8b&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_jpg%2FFGB4hYw9Fecp02I5I9F2EZNHib2IlpCiaVusNPcddU9D9OgYJfdrhxMs9ONCjmC8xFxd60iaDH0SN8sKoPHKkXxw1NBw5IcjbbZrB2pVhH46jA%2F640%3Fwx_fmt%3Djpeg%26from%3Dappmsg)

从开放协议到运行时底座：OpenViking 的三层按需加载架构与实测数据

二、OpenViking 的工程实践：用“开放虚拟文件系统”构建上下文数据库

围绕上述问题，我们在开源项目 OpenViking 中尝试将“开放文件的透明可控”与“面向 Agent 的运行时引擎”结合起来：把知识（Resources）、记忆（Memories）和技能（Skills）统一放进一个开放的虚拟文件系统（viking://），构建面向 AI Agent 的上下文数据库（Context Database）。

![图片](https://wechat2rss.xlab.app/img-proxy/?k=a6a18637&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_png%2FFGB4hYw9Fee3Imiax5HVA6YpSpwYa7cfxqTKqicA4BHzf03nxiaRnicVpoX278ib8oeia80l9cY0SBqX2WwR0148w2G9ic7dIhoyTYs3xPv2o9ZDk0%2F640%3Fwx_fmt%3Dpng%26from%3Dappmsg)

OpenViking Web Studio 界面：像管理本地文件夹一样，随时查看和编辑 Agent 的知识、技能与记忆

具体到日常研发与团队协作场景，这种架构带来了四点直观变化：

常见场景

常见做法

OpenViking 的架构做法

同时使用多个 Agent

不同编程或办公 Agent 各自维护上下文，切换工具需要重复配置背景

通过 MCP / Agent Plugins 1.0 统一连接同一 viking://空间，知识、技能与个人记忆按需共享

记忆透明与可维护性

记忆只以向量形式存储时难以查看，信息过时或偏差时不便修正

会话提炼出的记忆以可读、可编辑的 Markdown 文件落盘，随时审查与调整

大规模上下文检索

向量库全量检索，易引入噪音且上下文窗口压力大

按目录范围精准检索，配合 L0 摘要 / L1 概览 / L2 原文三层按需加载

团队共享与安全边界

缺少统一隔离机制，难以兼顾团队共享与个人隐私

原生支持多租户账号隔离与目录级访问权限控制，支持开源自托管

在 2026 年 5 月公开的评测（[https://blog.openviking.ai/post/openviking-benchmark-results/）中，OpenClaw、Hermes、Claude](https://blog.openviking.ai/post/openviking-benchmark-results/）中，OpenClaw、Hermes、Claude) Code 分别接入 OpenViking 后，LoCoMo 长对话记忆准确率从各自原生方案的 24%–57% 提升至 80%–83%，同时输入 Token 消耗降低了 34.3%–91.0%。

三、拥抱开放标准，参与社区共建

Interoperable Context 公开信的发布，标志着行业对“跨 Agent 上下文互操作”的重视进入了一个新阶段。

OpenViking 开源社区认同这一方向，并计划以开源社区名义申请加入 Interoperable Context 工作组。我们希望把在落地 MCP、Agent Skills、Agent Plugins 1.0 以及跨工具上下文管理过程中积累的一线工程实践（例如跨客户端生命周期触发、动态 MCP 端点与鉴权便携性、以及用户可选的开放记忆格式）带入讨论，与行业伙伴共同完善开放生态。

无论模型与 Agent 工具如何演进，让开发者和企业沉淀下来的知识与经验能够清晰可见、按需流动、长期复用，是我们持续探索的方向。

欢迎体验和参与 OpenViking 开源项目：

-

GitHub 仓库：

[https://github.com/volcengine/OpenViking](https://github.com/volcengine/OpenViking)

-

在线体验（Web Studio）：

[https://studio.openviking.ai](https://studio.openviking.ai)

-

官方文档：[https://docs.openviking.ai](https://docs.openviking.ai)

-

点击「阅读原文」，立即体验

加入 OpenViking开发者社区：试用中遇到问题、想聊 Agent 记忆的做法，扫码进飞书/微信群和我们直接交流。

![图片](https://wechat2rss.xlab.app/img-proxy/?k=5acc40ac&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_png%2FFGB4hYw9FedaNzzuxrALARkTHzaC78WhA4gP6Zf72DWUxt8HIygfSYicsR15NoCj7u27gk35yibiblic6eZibhrCAFXhMyRfxn0jX9qf7Uv8aMFI%2F640%3Fwx_fmt%3Dpng%26from%3Dappmsg)

![图片](https://wechat2rss.xlab.app/img-proxy/?k=ef1476ef&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_png%2FFGB4hYw9FecXUfThXiaJylcGG0LJbaJXiabVVuDvk8o9M8MHncJLvaiac3leLauicsmNtkqVU53X8B1KOK7wKvruYHXSq5AXIfSq8DOThjBgFRo%2F640%3Fwx_fmt%3Dpng%26from%3Dappmsg)

[阅读原文](https://www.volcengine.com/product/openviking-service?utm_medium=social%5cx26amp;utm_source=wechat_bytetech%5cx26amp;utm_campaign=ov_interoperable_context_20261208%5cx26amp;ov_target=landing)

[跳转微信打开](https://wechat2rss.xlab.app/link-proxy/?k=d96a7d91&r=1&u=https%3A%2F%2Fmp.weixin.qq.com%2Fs%3F__biz%3DMzI1MzYzMjE0MQ%3D%3D%26mid%3D2247525158%26idx%3D1%26sn%3D34fbd4652701d4389eac7587c9457c47)
