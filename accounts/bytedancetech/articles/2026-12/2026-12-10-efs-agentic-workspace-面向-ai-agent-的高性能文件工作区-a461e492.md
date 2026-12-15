---
schema_version: 1
article_uid: bytedancetech:2026-12-10:a461e492
account: bytedancetech
title: EFS Agentic Workspace，面向 AI Agent 的高性能文件工作区
source_url: https://mp.weixin.qq.com/s?__biz=MzI1MzYzMjE0MQ%3D%3D&idx=3&mid=2247525515&sn=f3ca0b777459d24155c3a7b58a05e4f6
published_at: '2026-12-10T20:06:00+08:00'
collected_at: '2026-12-15T19:50:00+08:00'
archived_at: '2026-12-15T19:52:36+08:00'
author: ''
digest: ''
content_hash: sha256:f8ba1365e139199e7ba9fd5b7549e8978a897959c8acbb9d2dc4e182b136d6b6
short_hash: a461e492
repost_of: null
---

![图片](https://wechat2rss.xlab.app/img-proxy/?k=58a2b5bd&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fmmbiz_jpg%2FFGB4hYw9FedEoXosxkGuIm79SO2fwmnEdgxgdOibWeRiaOUm6ibagRlZmOkDfNQMxAicazaA3SKRfdIftaJhWvGJGia4Djiby31uCH3dyJq0X2GB0%2F0%3Fwx_fmt%3Djpeg)

文章转载自：火山引擎Agent社区

01

Agent 场景对存储的新需求

当 Agent 从回答问题走向交付任务，存储需要同时满足用户体验、运行时状态接续和平台规模化供给三类要求：

-

对终端用户来说，可以在沙箱离线时提前上传或更新任务运行所需的依赖包和 Skill，也可以轻松查看任务运行中及结束后的文件。

-

对 Agent 运行时来说，需要存储提供标准 POSIX 语义，以广泛兼容 Agent 运行时使用的各类工具和应用；同时，依托存储的持久化数据保存和共享访问能力支持多 Agent 协作，并在换沙箱、跨会话或重试时保留中间结果，保证任务可接续。

-

对 Agent 平台提供者来说，存储则要能随用户和任务增长按需供给，让计算实例快速接入，并统一管理访问权限、配额和性能。

![图片](https://wechat2rss.xlab.app/img-proxy/?k=f8fb7faa&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_png%2FFGB4hYw9FeePAkjGv5oibkazEPbXfpUcMBibcXSRYvQGc3BgG97Xm4sZBThJISqYvR0nHE19j1YdPTuicmicbqbq8sCXZn6HQb0BPhcHZCGIIws%2F640%3Fwx_fmt%3Dpng%26from%3Dappmsg)

02

面向业务的文件存储工作区：EFS Workspace

传统文件存储作为 IaaS 层基础产品，以文件系统实例为基础交付单位。业务使用文件存储时需要先选地域、可用区、容量和性能规格，再配置网络、访问入口和挂载方式，最后为每个用户或任务创建目录、设置权限和配额。配置操作分散在资源、网络和目录三层，用户规模越大，多文件系统实例带来的重复配置越多、运维负担越重。即使通过 API 实现自动化交付，也需要实现繁杂的计算亲和、资源调度和分配策略。

以 Agent 场景为例，动辄数十万至数十亿级工作空间供给，访问配置、权限、配额和 QoS 等均为场景中的刚需能力。若采用传统文件存储方式，用户需自行维护大量文件系统实例，并为每个实例进行重复繁杂的目录级隔离和访问配置；实际上，这些数量庞大的存储空间具备高度相似性，用户缺少的是一个 PaaS 层的工作空间编排服务，它可以帮助用户一键配置、开箱即用，降低使用底层资源的复杂度。

EFS Workspace 正是为此设计，是面向用户提供的目录空间级编排服务，可以为不同业务场景配置不同的交付模板，随后依据模板自动化交付海量目录空间。Workspace 把同一类业务的工作现场作为整体交付，供给单位从文件系统上移到业务目录，统一定义空间归属与默认规则，交付具备统一配置规格的 Filespace，即目录空间，业务在其中组织用户、任务和目录树，不必面对底层文件系统。Filespace 是 Workspace 内提供的独立目录空间，也是业务直接使用的存储单元。业务可以挂载 Filespace，并在其中读写和保存文件。

![图片](https://wechat2rss.xlab.app/img-proxy/?k=4ab30631&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_png%2FFGB4hYw9FefRChjNKkOTUeCiczjjNstiaGhYGAZxyxysIxDVz5saspDpH1paBs3DHujDuwxLY5hd9mSeuj5JuWsSSNNoF0WoULiabB1rRCVXUw%2F640%3Fwx_fmt%3Dpng%26from%3Dappmsg)

Workspace 是一个 Region 级存储资源管理容器。整个架构中，业务只需使用 Filespace 的接入信息挂载访问即可，全程感知不到文件系统的存在，也不需要关注可用区的分布。初始化配置后，Workspace 会在用户指定的多可用区内自动维护预创建的 Filespace 资源池。当用户发起创建 Filespace 请求时，Workspace 会根据实时资源分布和业务负载情况，从 Filespace 预热池中选定目标，再按默认配置模板生成访问入口并返回给业务。

这套设计通过对业务逻辑高度抽象，来优化对应业务场景的使用体验，将具体业务特征模板化，进而一键复制，最大限度降低文件存储的使用复杂度。无论是预训练的 Dataloader 或 Checkpoint 存取，还是沙箱场景中的 Agent Runtime、Agent Use 或强化学习等场景，都可以按需归纳出对应的 Workspace，把用户从眼花缭乱的产品选型和繁杂的运维配置中释放出来。Workspace 让文件存储深入业务场景，充分匹配业务核心诉求、屏蔽无关特性，不求大而全，而是聚焦适配性。

Agentic Workspace 是弹性文件存储 EFS 面向 Agent 业务场景推出的一种 Workspace 形态，深度适配火山引擎云沙箱、AgentKit 等计算生态，是真正开箱即用的可隔离、可共享、持久化的 Agent 数据空间。

03

Agentic Workspace：面向 Agent 场景的存储范式

Agentic Workspace 是基于 Agent 场景、从存储需求特征中抽象出的存储工作区，按 Agent 的运行方式重新组织文件存储的交互方式，提供按需供给、高性能访问、持久留存与统一管理能力，支撑 Agent 应用在规模化下安全、稳定运行。

![图片](https://wechat2rss.xlab.app/img-proxy/?k=37755308&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_png%2FFGB4hYw9FedaDBYmlvX81c2uTM96KhoxcwEQSXCmEc9YmFPBAJ7c8UOPpnWZbrobKtMLN39NJpFW9B3JAladtOZbOnGdTwlW1VWpd0f6iaUg%2F640%3Fwx_fmt%3Dpng%26from%3Dappmsg)

统一接入与免挂载访问

-

Region 级资源管理：业务不用关心具体的可用区和文件系统，只需通过 Filespace 的统一访问域名接入；沙箱与存储同步调度并优先落在同一可用区，从而缩短挂载与访问时延。

-

双链路数据访问：沙箱走 FSX 客户端挂载，终端用户与上下游应用系统走 S3 API，不依赖沙箱运行环境在线，用户与 Agent 之间的素材和产物交付因而更加顺滑。平台也可以通过 S3 API 把依赖、Skills、配置等公共文件预先写进 Filespace，无需先启动沙箱再灌入数据，冷启动路径更短。

数据持久与任务接续

-

独立生命周期：沙箱释放后，代码、依赖、中间结果与产物继续保留；新沙箱挂载同一份 Filespace 就能接着做，工作现场可跨会话沿用。

-

文件锁：Filespace 支持文件锁，多人或多 Agent 协作时，多个沙箱可以同时挂载同一份 Filespace 并发读写；单个 Filespace 可以支持万级沙箱并发挂载，无需为每个沙箱复制一份数据。

安全与隔离

-

目录级隔离：每个 Filespace 单独做容量、文件数配额与性能 QoS 管理，一个用户的目录被写满、被突发读写拖慢，影响范围仅限于该目录，不会波及到同一 Workspace 里的其他用户。单个 Filespace 最高支持 100 PiB 容量、万亿文件数、百万级 IOPS。

-

双重鉴权保护机制：FSX 客户端和 S3 API 两条链路都支持 IAM 权限管理与 POSIX 用户身份模拟双重隔离，容器内的身份与目录权限能够对齐。

-

数据加密：FSX 客户端与 S3 API 两条链路都支持 SSE-C 加密，对 Filespace 中的素材、依赖与产物提供数据加密保护。

高性能与工具链兼容

-

完整 POSIX 语义：目录权限、文件锁、原子 rename 都按文件系统原样工作，Git、pnpm、SQLite、编译类工具可以直接运行，不需要为接入存储改造工具链。

-

小文件性能定向优化：匹配克隆仓库、解压依赖包、安装依赖、检索代码这类负载；再配合突发带宽模式，容量再小也能承受短时间的读写高峰。

规模扩展与便捷易用

-

一次配置，批量复制：随着业务规模持续扩大，目录供给与治理不可能逐目录手工完成，Workspace 在 Filespace 模板中一次完成权限、配额、QoS 与访问配置，后续按 0 参数持续供给亿级以上的 Filespace。

-

快速拉起，亲和调度：Workspace 维护 Filespace 预热池，按资源分布与业务负载自动亲和调度，端到端秒级交付，计算与存储就近挂载，过程中业务无感知。

-

弹性灵活，按需使用：容量 0 起配、按需扩缩，支持突发带宽，突发上限按需配置，匹配短周期任务的峰谷负载。

计算生态适配

-

毫秒级挂载：沙箱按任务频繁创建与释放，配套目录可以毫秒级挂载、卸载，任务密度高时挂载不再是瓶颈。

-

客户端资源优化：FSX 客户端资源占用量经过深度优化，单台沙箱主机可同时挂载千级 Filespace，侧面保障沙箱资源的供给密度与运行效率。

-

计算生态深度集成：与火山引擎云沙箱、AgentKit、字节云 TAE 等计算生态完成深度适配，支持内外部业务方快速对接。

豆包工作已在生产中使用 EFS Agentic Workspace，为每位豆包用户提供专属 Filespace。

![图片](https://wechat2rss.xlab.app/img-proxy/?k=332fcec7&amp;u=https%3A%2F%2Fmmbiz.qpic.cn%2Fsz_mmbiz_png%2FFGB4hYw9Fedxn94boj6E01wW16JjWAsjiamKJ4mF7PNEG9WHjzUnrvUH4ib3B0MNgyvgpeXe3XiaXydxDbuOHNxfI6JIuTNj6FxynhnwEvwOyY%2F640%3Fwx_fmt%3Dpng%26from%3Dappmsg)

任务启动时，沙箱接入用户专属 Filespace，并按需接入公共 Filespace 和项目共享 Filespace，任务文件写入各自的私有目录。沙箱释放后，依赖和产物仍可继续使用。EFS 按豆包专属 Agentic Workspace 规则供给和管理 Filespace，豆包工作无需另行规划底层文件系统。目前豆包工作已承接亿级用户规模，正在让豆包成为更多人的工作伙伴。

04

下一站：与业务深度耦合的目录空间

面向未来，Agent 业务有哪些变化正在发生：

1. 任务从 “一次做完” 变成 “反复试”：同一个目标往往要跑多个方案、对比结果、失败重试，如果没有一个可回溯的起点，试错就只能靠重跑，浪费时间和算力。

2. 模型生产把读写推到两个极端：强化学习的探索需要多个沙箱将轨迹与检查点并发写入同一空间，且必须看到一致的文件视图；评测则相反，是大量短任务同时只读拉取评测集与日志。同一套存储要同时接住 “并发写” 和 “批量读”，靠的不是单一带宽指标，而是文件锁、元数据和海量小文件的处理能力。

3. 文件留存比重在上升：轨迹、检查点、历史版本、旧产物越积越多，它们占容量也占成本。文件只进不出、冷数据长期占用热层，规模越大越难持续。

接下来，EFS Workspace 将朝着三个方向持续探索：

1. 给任务一个可信的锚点：通过目录级快照为每次实验固定起点，多分支据此并行探索、公平对比，失败时可回滚；目录级克隆从同一基础版本 Fork 出多个独立 Filespace，各自演进、互不干扰。

2.进一步优化性能：提升解压、编译等场景中的小文件性能；优化跨可用区访问时的缓存命中，避免每次小文件读取都走远端网络；支持更灵活的读写带宽分配策略。

3. 把成本管起来：支持生命周期和冷热分层，长期不动的数据自动下沉、热点数据按需取回，容量扩得上也收得回。

Agent 场景对文件存储的要求，是接入、隔离、性能、安全与供给的全面到位，EFS 的答案是换一种交付方式：从文件系统实例到面向业务的工作区，把存储的交付单位细化到工作目录，把供给和治理统一到业务空间，EFS Agentic Workspace 在实践中验证了这套模式的可行性。随着 Agent 应用走向规模化运行，EFS 将继续围绕业务的运行方式演进，构建与业务深度融合的文件存储新形态。

[阅读原文](https://www.volcengine.com/product/efs?_vtm_=a441938.b75322.0_0.0_0.0.942_7704972540423276058%5cx26amp;utm_medium=waibumeiti_jigou%5cx26amp;utm_source=waibumeiti_jigou_mianfei_kaifazhe%5cx26amp;utm_term=kaifazhe_wechat%5cx26amp;utm_campaign=20261209%5cx26amp;utm_content=efs)

[跳转微信打开](https://wechat2rss.xlab.app/link-proxy/?k=7e45c711&r=1&u=https%3A%2F%2Fmp.weixin.qq.com%2Fs%3F__biz%3DMzI1MzYzMjE0MQ%3D%3D%26mid%3D2247525515%26idx%3D3%26sn%3Df3ca0b777459d24155c3a7b58a05e4f6)
