---
schema_version: 1
article_uid: beautyarch:2026-12-25:0821fa0d
account: beautyarch
title: Pi 发布新产品 Roam 架构拆解：不是给 CLI 套壳，而是重做了一套 Agent 运行时
source_url: https://mp.weixin.qq.com/s?__biz=MzIzODIzNzE0NQ%3D%3D&idx=1&mid=2654459780&sn=538b96a91010c0342b286b319cdb6400
published_at: '2026-12-25T08:00:00+08:00'
collected_at: '2026-12-29T10:15:00+08:00'
archived_at: '2026-12-29T10:11:56+08:00'
author: 玄姐
digest: Earendil 在 2026 年 12 月 21 日开放了 Pi Roam 的 Public Alpha，本文以官方仓库主干源码和官方文档为准，拆解 Pi 与 Pi Roam 的关系，以及支撑它运行的五块基石。
content_hash: sha256:71ab6196fd73243392e5452d7d99eb59b50aaa867243ce64e10a272954b3fe55
short_hash: 0821fa0d
repost_of: null
---

大家好，我是玄姐。

Earendil 在 2026 年 12 月 21 日开放了 Pi Roam 的 Public Alpha，代码以 MIT 协议放在 earendil-works/pi 仓库的 apps/roam 目录下。

官方给它的定位是「小型 Agent 操作系统」：装在你自己控制的机器上，用浏览器或桌面客户端打开，可以把 Coding、文档、看板、邮件或字形编辑器装进去，也可以把同事邀请进来一起用。Agent 不只是聊天对象，它还能读取、修改这些应用里的数据，甚至现场写出新应用。

如果把 Pi Roam 只理解成「带多人协作的网页版 Pi CLI」，就会漏掉它最有意思的工程选择。对照官方源码可以看到，Pi Roam 的 Agent 循环、会话存储、进程边界和 UI 组织方式，和终端里的 Pi CLI 都不是同一套实现。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSnVs7PGLQrmCrBzO4QdlWaQkaFAUxibLxObBBLl1GcrVAdJ8PUuq3w8JqJXxA5IuxtUKFpADEJ7EGOIlmk5wiaG6PQ0roQKaP0aI/640?wx_fmt=png&from=appmsg)

本文以官方仓库主干源码（核对提交 a6f957f，@earendil-works/pi-roam 版本 1.11.0）和官方文档为准，拆解 Pi 与 Pi Roam 的关系，以及支撑它运行的五块基石：Chord、Pi Durable、Code Mode、Things 权限模型和插件热重载。

PS：AI 更多案例深入免费学习去这里，扫码直达官网：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSmRdiaCtliaqZ29KkvdxIkriaLV0q0JwsQVCjPAgqbHCPVic9KtrOVO5XWH1oevoLOqzujCJu3gy4XuHUfvavChhk04w8XkIGiamUEQ/640?wx_fmt=png&from=appmsg&watermark=1&wxfrom=5&wx_lazy=1&tp=webp#imgIndex=1)

-
-
-

```
`1.打开 AITutor 新一代 AI 原生学习伙伴：www.aiaitutor.com ``2.在首页输入"你想学习的AI知识” 就能看到更详细更丰富案例。``3.包含了图文、视频、播客、闪卡、代码、测验等9种学习模态。`
```

# 一、先校准一个事实：Pi Roam 不是给 Pi CLI 套壳

「和 Pi CLI 用同一套底层技术」这句话只对了一半。

它们确实在同一个 Monorepo 里，也共享模型接入、Code Mode、Schema、MCP 等基础包，遵循相近的 AGENTS.md、Skills 和 models.json 约定。但在 Agent 主循环和应用运行时上，两者分得很开。

直接看 package.json 的依赖关系最清楚：

层次

Pi CLI（packages/coding-agent）

Pi Roam（apps/roam）

Agent 主循环

@earendil-works/pi-agent-core

@earendil-works/pi-durable

模型统一接入

@earendil-works/pi-ai

@earendil-works/pi-ai

Code Mode

@earendil-works/pi-codemode

@earendil-works/pi-codemode

应用与界面运行时

pi-tui，面向终端的差分渲染

@earendil-works/chord + React，面向多进程与浏览器

工具执行位置

本机进程环境

@earendil-works/pi-env 抽象出的 Machine

扩展单位

Extension、Skill、Package

Plugin，内部再分 Server、Worker、Web 三个 Facet

apps/roam 没有依赖 pi-coding-agent，也没有依赖 pi-agent-core。它复用了 Pi 家族的模型层和工具执行底座，重新搭了一个面向「多人、多会话、多应用、长期在线」的运行时。

把官方发布的几个包放进一张分层图，关系就清楚了：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSll71JH8LIMOMxXjAic8DOp5iagYygDDB0icL9n4ibmX3uyQRMy7X3NnjJYR6Yfx4T8G4HN2DB5FXEJ44nxOcb2J6rVQVAoiaN2okb4/640?wx_fmt=png&from=appmsg)

 官方在发布文章里也明确说，Pi Roam 目前不取代 Pi CLI，两者还不能一一映射，Roam 也还没有好用的终端界面。所以更准确的关系是：同一套 Pi 技术家族下的两条产品线，一条把终端 Coding Agent 做深，一条探索 Agent 原生的共享应用平台。

# 二、进程拓扑：一个 Pi 服务端，每个会话一个 Worker

Pi Roam 采用的是「One Pi per person」模型。这里的「每个 Pi」不是指每个聊天消息，而是指一套独立的 Pi Roam 安装：它有自己的服务端进程、配置目录、数据目录和所有者，别人可以通过邀请加入。

它的进程结构可以画成下面这样：

![图片](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSkwPb5ckj2lylhQU2omjYqgJDcjWK4gl6pQlOvN4z4O6HicKuDD3pdSEjMZqvEdvwDpQrFGdic28B1Fqc0X4mwWHu9bicgE3TTwt0/640?wx_fmt=png&from=appmsg)

这套结构里有四个细节值得拆开看。

第一，服务端是统一入口和权限仲裁点，Worker 之间互不直连。

页面和其他客户端都通过 /chord WebSocket 连到 Server。客户端想持有某个会话的对象时，Server 先查 SessionAccess 做路由准入，确认这个人对会话的 Agent Thing 有相应 Ticks，再建立通往该会话 Worker 的 IPC 路由。准入没通过之前，Worker 甚至不需要为这个请求启动。

第二，一个 Worker 对应一个 Session，不对应一个 Agent 或一条 Subagent。

官方文档写得很明确：Session 是一个带有自己 Agent 的 Place，里面有主 Agent，也有它启动的 Subagent，每个 Agent 有自己的 Conversation。pi.subagents 插件让这些子会话运行在同一个 Session 的 Durable Harness 里，共享这个 Worker 进程和存储，同时可以有独立的模型选择、工作目录、工具 Allowlist 和消息队列。

这带来两个直接好处：

-

主 Agent 和子 Agent 可以并行干活，子会话的上下文、任务和恢复点彼此独立。

-

它们仍然属于同一个会话边界，权限检查、进程隔离和 UI 订阅不需要跨一套新的进程拓扑。

第三，Worker 按需拉起，空闲回收，进程故障有退避。

内置 pi.runner 插件负责本地进程管理：会话第一次被使用时 Fork Worker，空闲约 5 分钟且没有未完成的引用、调用或 Job 时自动关闭，下次使用再拉起。启动 60 秒未就绪会被杀掉；Worker 崩溃或链路丢失后，会话先标记失败，再按 1 秒起步、翻倍递增、最高 10 分钟的退避恢复，也可以通过重试或插件 Apply 立即恢复。

外层还有一层 supervisor 守护后台 Server。Server 崩溃后按 1、2、4、8 秒退避重启，连续崩溃的退避上限为 30 秒。

第四，终端进程比页面和 Worker 活得更久。

pi.terminals 把终端交给目标机器上的 pi-env Daemon 保管。关闭网页、插件 Apply、Server 重启甚至连接断开，都不会直接把 Dev Server 这类常驻程序杀掉。对有使用权限的人来说，下一次打开还能重新接上原来的终端。

# 三、Chord：把跨进程应用拆成「对象 + 引用 + 事务文档」

理解 Pi Roam 为什么能把页面、Server、Worker 和插件拼在一起，关键是 Chord。

Chord 是仓库里的独立包 @earendil-works/chord，官方对它的定义是：构建跨进程对象应用的运行时。它不依赖其他 Pi 包，核心解决四件事：对象契约、跨进程引用、持久化状态与增量同步、插件热重载。

## 3.1 Contract、Facet 与 Reference

Chord 里的对象不是直接 new 出来互相传引用，而是先声明一个带版本的 Contract：

-

类型名、版本号 version。

-

params：用来定位实例的参数，比如 { session } 或 { language }。

-

members：公开的状态字段和方法，参数和返回值用 JSON Schema 描述。

-

所在 Host：这个对象类型由 Server、Session 还是其他 Host 提供。

插件为某类 Host 写的声明叫 Facet。Factory 只负责声明「这类对象长什么样」，真正的激活、缓存和生命周期由 Chord 接管。

调用方拿到的永远是 Reference，不是内存里的对象本体。await host.get(...) 返回的引用一旦可用，就是 live 且完成初始化的；状态可以通过 Watch 订阅，方法调用变成一次远程或本地调用。最后一个持有它的引用 release() 后，对象实例才有机会回收。

这套机制让「本地调用」和「跨 WebSocket 或 IPC 调用」在编程模型上保持一致。浏览器上的 React 组件订阅一个对象，Worker 里的插件调用另一个对象，走的是同一套 Contract。

## 3.2 Principal 由链路盖章，不能由客户端自报

多人系统最容易出问题的地方是身份伪造。Chord 的规则是：每条 Link 在握手时确定 Principal，后续经过这条 Link 的调用都带上这个链路身份，客户端在参数里塞什么身份字段都不算数。

在 Pi Roam 里，Principal 主要有几类：服务端自己、已登录的人、某个会话的 Worker。不同主体的权限并不是靠前端隐藏按钮实现的：

-

浏览器页面以具体的人作为 Principal，Server 根据这个角色计算出它能拿到哪些对象和方法。

-

一个来自访客的调用，如果通过服务端代码继续向 Worker 获取对象，Chord 会把调用者的 Principal 继续传下去，而不是自动升级成服务端权限。

-

如果是服务端或 Worker 以自己的身份主动调用，则使用 Host 自己的 Principal。比如 Worker 向上汇报自己的运行状态，在 Server 看来身份就是「这个 Worker」，而不是它当前服务的某个用户。

-

对象实例的身份里包含 principalKey。不同 Principal 或不同授权状态拿到的视图可以相互隔离；权限被撤销时，Chord 能按撤销规则结束对应对象、关闭子链路并终止相关 Job。

这也是为什么官方敢说「即使改上面的应用，底层的权限和数据也不容易坏」：准入检查发生在对象路由和方法层，而不是只画在 UI 上。

## 3.3 状态同步：权威提交在前，Delta 增量分发在后

很多多人协作系统会直接说自己用了 CRDT。Pi Roam 更准确的描述是：一般对象状态由 Chord 的权威对象和 Store 提交，客户端拿到有序副本；协作文本另有基于字符 ID 和 Tombstone 的合并机制。 两者不要混为一谈。

对普通对象来说，一次状态变化大致走这条路径：

-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-

```
`方法调用 / 工具动作``       │``       ▼``Chord Document / Table 事务修改``       │``       ▼``先写入 Store，完成提交``       │``       ▼``生成新的不可变 Revision，并计算 JSON 结构差异（Delta Ops）``       │``       ▼``通过 Watch / WebSocket 推给各个副本``       │``       ▼``副本按顺序 applyImmutable(base, ops)，UI 重新渲染`
```

Chord 的 @earendil-works/chord/delta 做的是不可变 JSON Revision 和精确操作批次，不是让客户端随便改一份本地 JSON 再双向合并。prepare() 只是在草稿上算出变更，只有 adopt() 被采纳后才成为新的权威状态。

网络慢或消费者处理不过来时，Chord 会用 PendingOps 把积压的多次修改折叠成一批，减少重复计算。如果积压超过阈值（比如折叠前超过 10,000 个操作），就直接退化为一次根节点替换 [["r", newestValue]]。断线重连或迟到加入的客户端先拿当前快照，再接后续增量，不需要回放完整历史。

## 3.4 多人同时编辑文本，为什么又单独做了一套？

Markdown 文档是例外。一个人正在打字，Agent 同时在改另外两段，单靠「先提交覆盖全文字符串」很容易互相覆盖。pi.markdown-documents 使用的是底层基于 articulated 的 IdList 共享文本：

-

文档里的每个字符或文本段都有稳定的元素 ID，修改通过插入、删除等 Mutation 元组表达，而不是只传「第几行改成什么」。

-

插入会引用锚点 ID（afterBunch + afterCounter），删除引用一段字符 ID 范围。即使两边并发编辑，也能根据 ID 顺序确定合并结果。

-

删除过的 ID 会保留 Tombstone，这样一条晚到的「在某字符后面插入」不会因为锚点刚被删就丢失。

-

服务端把文本修改放进同一个事务串行提交，一行日志对应的发布和持久化在同一个 Commit 里完成，因此不会出现「别人看见了这次修改，重启后数据库里却没有」的分裂状态。

-

日志窗口有界，定期写入 Snapshot；当 Tombstone 和 ID 列表膨胀到一定程度时执行一次 Fold，给当前文本重新生成紧凑 ID，建立新 Lineage。客户端落在 Fold 点之前的未确认输入会按位置映射过去，避免丢掉正在输入的内容。

连评论也利用了这一点：人对一段文字写的评论，锚点记录的是字符 ID，而不是固定偏移量。别人在评论前面加了两句话，评论仍然跟着原来的文字走。点击「发给 Agent」后，服务端从当前正文里取出引用文本，连同评论内容、发送者身份和 requestId 一起写进会话 Transcript，成为主 Agent 的一条输入。

光标、正在拖动什么、谁打开了哪块画布这类瞬时信息则走 Presence 或 Event，不需要每条鼠标移动都落盘。

# 四、Pi Durable：把一次模型循环变成可恢复的任务图

如果说 Chord 解决「谁拥有什么状态、别人怎么订阅和调用」，Pi Durable 解决的就是「Agent 跑到一半进程没了，接下来怎么办」。

Pi Roam 的每个 Session Worker 在启动 Harness 时，会调用 StoreStorage.open(runtime.store, STORAGE_OWNER, ...)，直接把当前 Session 的 Chord Store 作为 Durable 的存储后端。换句话说，会话的 Agent 任务、Transcript、工具状态与 Session 级插件 Worker 侧声明的表，落在同一个会话 SQLite 存储体系里，只是通过 Storage Owner 命名空间隔开表名。

## 4.1 先提交，后展示；阶段推进前先存 Checkpoint

Durable 把模型请求、工具调用、用户自定义后台工作都抽象成 Task。任务按 Phase 推进，每个 Phase 结束时通过 runtime.commit() 写入新状态或 Checkpoint，然后才进入下一阶段。

这个设计决定了恢复粒度：恢复发生在阶段边界，而不是假装任意一行 JavaScript 执行到一半都能无损续跑。

官方文档对此并不遮掩：

-

一个 Phase 内部没有「存一半」的魔法。进程重启后，未完成的 Phase 会从它的开头重新执行，因此副作用要拆到清晰的 Phase 边界，或者在 Phase 内做幂等。

-

需要等待外部事件或定时唤醒的任务，可以直接以 Sleeping 状态提交，截止时间写入存储。Worker 进程退出也不影响这个「闹钟」，重开后到点再唤醒。

-

提交用户消息时支持 requestId。客户端因为超时重发同一个 requestId，拿到的是原来的 Submission，不会再给模型投一遍同样的请求。

-

任务与任务之间形成所有权树。终止一个父任务会按自底向上的顺序清理它拥有的子任务；后台任务和当前轮次的前台任务可以分开管理，普通 Stop 不会顺手杀掉明确要求留在后台的工作。

## 4.2 模型请求、工具调用和中断恢复分别怎么处理？

进程崩溃发生在不同阶段，代价并不一样：

崩溃发生的位置

Durable 的恢复策略

模型流式响应过程中

半截回答保留在 Transcript 中并标记 aborted，本次请求计为一次失败尝试，按退避重试；若正常关闭 Harness，未完成请求也会重发

正在获取 Deferred 模型的异步结果

不重新发起生成，下一轮改为继续轮询原结果，取消任务时再取消

工具执行过程中

可安全重跑的工具重新执行；不能安全重跑的把「被中断」作为结果告诉模型，让模型决定下一步

确定性把进程跑崩的任务

每次重启累计计数，默认达到 restartLimit = 5 后把任务判为 faulted 或结束运行，防止无限崩溃循环

所以 Durable 给的是可恢复的会话与任务状态机，不是对所有外部 API 的「绝对恰好一次」承诺。支付、发邮件、写第三方工单这类有外部副作用的操作，仍然需要业务方提供幂等键或分阶段提交。

## 4.3 多个人同时催一个 Agent，消息怎么排队？

多人共享会话时，很容易出现一个人还在看工具输出，另一个人已经按了发送，第三个人又想纠正方向。Durable 为 Busy 状态下的输入提供了明确的策略：

-

follow-up（默认）：放进 Inbox 排队，当前 Run 回答完再开始下一轮。

-

steer：插到当前工具轮次之后，让正在干活的 Agent 及时调整方向，但不打断正在执行的工具。

-

reject：忙的时候直接拒绝提交。

这套队列也支持撤回，配合 Roam 的 Stop 逻辑，被中止时还没发出去的用户输入可以退回到各自的输入框，不至于让同事敲的一段话凭空消失。

长上下文方面，Compaction 本身也是一个 Task。接近模型上下文窗口阈值时，后台提前生成摘要，在下一个 Turn 边界插入；旧消息仍然留在持久化存储里。上下文相关插件还提供搜索历史消息和 Handoff 工具，让 Agent 在需要时回查原文，而不是把早期记录永久抹掉。

# 五、工具与 Code Mode：不把所有 Tool Schema 塞进提示词

一个「一切皆插件」的系统，很快会遇到工具爆炸。看板有十几个方法，文档有读写和评论，终端有开关和读写，SSH、MCP、浏览器小组件、子 Agent 再加进来，如果把所有工具的完整 JSON Schema 一次性放进 System Prompt，上下文成本和选择错误率都会迅速上升。

Pi Roam 的默认答案是在 pi.harness 中开启 Code Mode：

-

大部分工具被收进各自的命名空间，平时提示词里只放一行命名空间说明。

-

模型先通过 api("命名空间") 按需查询这个命名空间的说明、工具列表和参数结构。

-

模型写一段 JavaScript 脚本，在脚本里多次调用 await tools.pi__markdown_documents__document__read(...) 这类工具，用循环、过滤和条件分支处理中间结果。

-

嵌套工具调用的中间输出不进入模型上下文，只有脚本最后通过 text() 或 return 返回的内容进入 Transcript。

内置的 read、write、edit、bash 四个 Coding Tool 仍然保留为 Direct Tools，方便模型直接调用；其余大量应用工具、Things 工具、文档工具、终端工具和 MCP 工具都可以放在 Code Mode 后面。tools 开关还能按 Place 配置，某一层 Workspace 可以单独关掉 bash、限制 bash 输出字节数，或者用策略文件锁死配置。

Code Mode 的沙箱到底是什么？

Roam 给每段 Code Mode 脚本起一个独立的 Worker Thread，里面跑 QuickJS 的 WASM 虚拟机，默认堆内存上限为 64 MiB，受 timeout_ms 时间预算和输出 Token 预算约束。

VM 里没有 process、require、fetch、模块系统和定时器，唯一的能力就是宿主注入的工具函数。脚本重启恢复时采用重放机制：重新执行脚本，把已经成功完成的工具调用结果直接喂回去，已经完成的调用不再执行一遍。

这里必须划清一条边界：

>

QuickJS 沙箱隔离的是「模型写的编排脚本」，不是脚本里调用的 bash 工具。

脚本本身碰不到宿主的文件系统和进程，但一旦它调用 bash 或 write，命令最终是在会话指定的 Machine 上，以那个执行环境拥有的系统权限运行的。想要 Shell 也跑不出去，必须把 Machine 换成真正的隔离环境。

# 六、Places、Things 与 Ticks：人和 Agent 共用的权限骨架

Roam 的权限模型比「Workspace 分管理员和成员」细得多，核心由三个概念组成。

## 6.1 Place 是一棵树，Thing 是挂在树上的类型化对象

Place 是工作区节点：最顶层是 Global，下面是 Project、Session 等 Workspace，Session 下面还可以挂自己的东西。

Thing 是某个插件定义的一个具体实例，比如一份 Markdown 文档、一块画布、一组 Coding Tools 开关、一个 MCP Server、一条 SSH 主机配置、一个模型 Provider 登录。每个 Thing 属于一个 Kind（类型），由插件声明它有哪些状态、哪些方法、哪些 Tick。

挂在 Place 上的 Thing 分两类行为：

-

配置类（Instructions、Coding Tools 开关、Skills 配置、Session 默认值）：会影响当前 Place 以及它下面的所有子 Place。有些配置是叠加的（比如多个 Instructions 一起生效），有些是唯一生效的（比如 Coding Tools，下层可以通过 Override here 覆盖上层，或者 Disable here 禁用上层来源）。

-

内容类（文档、画布等）：放在哪里就在哪里使用，权限随所在位置和单独分享规则决定。

## 6.2 角色只负责给「档位」，真正决定能干什么的是 Tick

Roam 的角色有四档：Viewer、Participant、Editor、Admin，也可以用 None 显式移除。上级 Place 的角色默认向下继承，把 Place 设为 Private 可以切断这层继承。

但「你是 Participant」本身并不直接等于能改某份文档。每种 Kind 会声明自己的 Tick（能力刻度），并写清楚这个 Tick 给什么身份、最低哪个角色能获得，以及它包含哪些成员权限：

角色

在文档、会话等对象上的典型含义

在 Machine 上的规则

Viewer

读取内容、查看状态和终端画面

See（read）：能看，不能敲键盘

Participant

参与会话、发送消息等互动操作

仍然只有看终端的权限

Editor

编辑文档、修改允许编辑的应用数据

在对应 Place 上获得 Use（use）：能开终端、传文件、操作机器

Admin

分享、授权、管理配置

管理更高层配置，不等于绕过所有检查

机器这一条最容易被误解，所以 pi.environments 把它单独做成了三条规则：

-

人想动手操作机器，需要在打开的 Place 上拥有 Use。

-

Agent 想在机器上执行 Coding Tools 或命令，需要拥有 Work here（work）。

-

光有 Session 里的 Viewer 或 Participant 身份，不足以让人往终端里敲命令，也不能让 Agent 在那台机器上跑命令。

对 Session 自己的 Agent，系统给的初始权限也有封顶设计：它是自己 Session 的 Editor，但从上层继承下来的 Thing，通常最多只有 Participant 权限。 比如它能说话、推进自己的工作，却不能顺手改掉上层项目里的共享规则或替别人改权限。需要更高权限时存在明确的授权与临时提权机制，并且有记录和到期处理。

权限判断也不是插件各自随便写。底层的 ThingsStore 是这些表的唯一写入者：每次写入在事务提交前先做权限与结构检查，检查通过才暂存修改，最后和清理、派生任务一起提交。调用者没权限时，返回结果也不会顺带泄露目标对象的内部信息。

## 6.3 密钥放在哪里？

pi.secrets 用 AES-256-GCM 加密保存模型供应商 Key、MCP 登录信息和 Radius 登录信息。默认文件 Vault 的主密钥放在数据目录之外的保护文件里，macOS 上还可以迁移到 Keychain。备份里只带密文和密钥指纹，不带主密钥。

更关键的是运行时隔离：Worker 和 Agent 拿不到 Vault 里的密钥明文，明文也不会进入页面、Prompt、工具结果或 Transcript。只有插件的 Server 端代码在构造某一次外部请求时读取密钥并放进 Authorization Header。这也是后面 Gondolin 插件能用「占位符注入真实密钥」的基础。

# 七、一切皆插件：Roam 怎样在运行中改写自己

打开 apps/roam/plugins，核对源码时能数到 45 个内置插件目录。连默认的 Coding 应用、文件、Git、终端、登录、插件管理本身都是插件。

真正不能被关掉的底座很小。src/required-plugins.ts 列出的六个基础必需插件是：

-

pi.sign-in：验证链路身份，签发 Owner Link。

-

pi.chrome 和 pi.things：页面基础框架和对象管理界面。

-

pi.host-bridge：页面与桌面 App 宿主桥接。

-

pi.control：插件开关、Apply、重启和停止。

-

pi.runner：拉起并管理 Session Worker。

理论上把这六个之外的内置插件全关掉，剩下的就是一个能登录、能管插件、能跑会话进程的底座，再从零搭一个完全不同的工作台。

## 7.1 一个插件拆成三块代码

一个标准插件目录大致长这样：

![图片](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSmRvExY37gqtZUMpINiabYU51Km1m4gQPwQBx9j5LyksIWhMHlgUSBek0IEFxHQaykxOsOA0rKfKdpN9zicZuLp2phoBbDbmkhog/640?wx_fmt=png&from=appmsg)

这三块代码的信任级别完全不同：

-

server.ts 跑在 Server 进程里，能访问服务端 Store 和路由，是可信代码。

-

worker.ts 跑在对应 Session 的 Worker 进程里，通过 thingTools 或 thingHarness 给 Agent 提供工具、Hooks 或 Prompt 片段。

-

web.tsx 跑在浏览器里，通过 thingPage、appView 或向各种 Registry 贡献组件来画界面。

为了保护边界，Roam 要求插件通过 @earendil-works/pi-roam/v1 及 /v1/server、/v1/worker、/v1/web 等公开入口导入 API，而不是随便直接引用内部 Chord 对象。被多个 Facet 引用的 Contract 在构建时会打包进各自的产物副本，这样改一次 Contract，引用它的插件都会触发重新加载。

## 7.2 App 只是页面的一种组织方式，数据不绑死在 App 里

在 Roam 里，App 是注册在页面端 Apps Registry 里的一个视图，比如 Home、Coding，或者你自己写的看板 App。Server 本身并不解析「这是什么 App」，它只认 Workspace 上的 opensWith、对象上的视图以及 URL 参数。

URL 可以直接定位到具体 Place 和具体对象，并用 ?app= 指定由哪个 App 打开。同一份文档或同一个会话，可以在 Coding App 里看，也可以被你自己的业务 App 用另一种布局展示。

看板之所以能「点卡片给 Agent 派活」，本质不是看板 UI 有了特殊魔法，而是它通过同一套对象方法调到了会话和 Agent 工具：界面按钮和 Agent 的代码工具最终都能落到带权限检查的服务端方法上。

## 7.3 Agent 自己写插件，然后热替换进运行中的系统

Roam 的自扩展闭环由三样东西接起来：

第一，Agent 自带「读系统说明书」的工具。

pi.docs 提供 pi__docs__tools__list 和 pi__docs__tools__read，里面既有 pi:plugins、pi:writing-plugins、pi:recipes 这样的官方指南，也有每一个插件自己的 README.md 和 docs/.md。Agent 不需要把整个源码塞进上下文，先列大纲，再按章节读，就能知道某个 Kind 怎么声明、某个工具怎么加。

第二，Agent 有创建、修改和应用插件的工具。

在拥有 Work on This device 的前提下，Agent 可以调用 pi__control__plugins__new 新建一个独立插件仓库，修改里面的 TypeScript 和 React 代码，再调用 pi__control__plugins__apply 让系统热更新。命令行对应的入口是 pi-roam plugin new 和 pi-roam apply。

第三，Chord 支持跨 Host 的滚动热重载。

执行一次 apply 时，Chord 用 esbuild 重新构建发生变化的插件 Facet，按 Server → 正在运行的 Worker → 浏览器页面脚本 的顺序推出新版本：

-

如果新代码构建或加载失败，旧代码继续跑，错误单独上报，不会把正在用的页面搞崩。

-

正在旧代码上执行的方法调用有最多 reloadDrainTimeout 的排空时间跑完；排空期间新来的调用会稍等，随后交给新代码执行。

-

存在 Document 和 Table 里的数据原样保留；放在临时可写内存（self.writable）里的值会重置。

-

页面上的组件会重新挂载，usePageState 这类页面状态可以保留，滚动位置尽量不动。

-

修改 src/ 底座代码、Chord 本身或 React 这类基础包时，apply 不会硬做热替换，而是明确返回 restart needed，要求重启 Server。

这里也有一个维护上的硬约束：表和文档迁移只向前，不提供降级迁移。 插件把表版本从 1 升到 2 后，旧代码会拒绝打开版本为 2 的存储。迁移失败要在新版本里修着往前走，或者停服后用旧版本加之前的整目录备份恢复。让 Agent 自动改插件虽然顺手，但生产数据模型不能像改 UI 那样随手回滚。

## 7.4 还有一条轻量路线：HTML Widget

如果只是让 Agent 写一个小表单、图表或一次性小工具，不一定非要写成完整插件。pi.html-widgets 允许 Agent 直接写一份完整 HTML：

-

每次修改保留一个版本，所有打开的人共享同一份 JSON pi.state。

-

页面通过 pi.send 给会话主 Agent 发消息，Agent 也有工具查看谁打开了 Widget，或在已打开的 Frame 里执行代码。

-

每个 Widget 放在独立的 Sandbox iframe 中运行，属性是 sandbox="allow-scripts allow-modals"，刻意不带 allow-same-origin，再叠加 CSP 限制，因此拿到的是不透明 Origin，读不到 Pi 主站的登录态、Storage 和其他对象。

于是形成了很清晰的两级扩展模型：轻量交互原型用隔离的 HTML Widget，正式沉淀成数据类型、权限、Agent 工具和完整 App 时用三端插件。 前者边界更安全，后者表达能力更强。

# 八、回到看板「Start」按钮：用公开机制走通整条链路

原文里最有代表性的场景是看板：第一版只是聊天窗口里的小组件，后来长出待办、进行中、已完成三列，最后点击卡片上的 Start，就能把任务交给 Agent。

这块演示看板本身不是当前仓库里的内置插件。下面不猜它没公开的每一行代码，而是用仓库里已经落地的公开机制，还原一个同类看板在架构上应该怎么跑：

-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-

```
`① Agent 根据需求编写 Kanban 插件``   contract.ts 定义卡片 / 看板 Kind、状态字段和 Ticks``   server.ts   实现创建卡片、移动卡片、派发任务的方法与持久化``   web.tsx     画出分栏和卡片上的 Start 按钮``   worker.ts   （可选）把看板查询和派单也暴露成 Agent 工具``
``② pi-roam apply 热加载插件``   Server、Worker、浏览器依次切到新代码，不重启整个 Pi``
``③ 同事通过邀请链接进入同一个 Place``   Server 根据其角色与卡片 Kind 的 Ticks 计算出可调用方法``
``④ 有权限的人点击 Start（或 Agent 调用派单工具）``   服务端再次检查权限，而不是相信按钮处于可点击状态``
``⑤ 看板创建或关联一个 Session，向主会话投递任务``   输入中带上卡片标题、描述、约束与回调上下文``   requestId 保证重试不会重复投递``
``⑥ Agent 在会话指定 Machine 的目录里读写代码、跑测试``   进度、终端输出、Diff 和评论通过 Chord Watch 实时推给所有观看者``
``⑦ 人可直接在共享文档或 Diff 评论上指出问题``   评论作为带作者身份的消息进入同一会话，Agent 接着修改`
```

如果你自己动手实现第 ⑤ 步，有一个分布式状态上的坑值得提前知道：看板数据通常在 Server 的 Things / 插件 Store 里，而会话输入和 Harness 任务在对应 Session Worker 的 Store 里，这是两个独立存储。

因此不要假设「卡片改成进行中」和「会话成功收到任务」能被一个本地 SQLite 事务同时包住。稳妥的做法是把派发做成显式状态机：

-

先在卡片上写入 dispatching 状态、目标会话和本次唯一的 requestId。

-

再向 Session 发送带同一个 requestId 的任务，利用 Durable 的 requestId 去重。

-

成功后把 Session 返回的引用和状态写回卡片；如果超时或 Worker 正在重启，保留 requestId 做幂等重试或对账，而不是换一个新 ID 盲目重发。

理解了这一点，也就理解了为什么官方强调「底层数据不坏、权限不乱」比「UI 会不会动」重要得多：UI 可以随时重写，跨 Store 的编排一旦设计草率，最后的一致性还是得靠业务状态机兜底。

# 九、权限不等于沙箱，本地优先也不等于离线就能远程用

谈 Pi Roam 的落地，有两条边界必须单独拎出来说。

## 9.1 Roam 的权限管不到 Shell 的另一层

官方发布文章说得很直白：Alpha 首发版默认没有给 Agent 的 Shell 加内置沙箱。你在 Roam 里设置某人不能改文档、某个 Agent 不能碰某个 Thing，这些规则在 Roam 的「对象层」生效；一旦 Agent 获得了在某台 Machine 上执行 bash 的 Work 权限，它能读写哪些文件、连哪些内网端口，取决于运行命令的操作系统账号和环境本身。

所以官方示例里那句「选定一个项目文件夹」不是文件系统沙箱边界。插件本身同理：第三方插件的 server.ts 和 worker.ts 是进程里的可信代码，装一个来路不明的插件，安全级别接近在这台机器上跑它的代码。

过渡期已经有官方团队成员提供的 Gondolin 插件方案：badlogic/pi-roam-gondolin。它把一种新 Machine 加进 Roam，让 Agent 在本地 Linux micro-VM 里工作：

-

本机文件夹按需挂载进 VM，默认只读，需要写再显式打开；Pi 自己的数据目录和状态目录禁止挂载。

-

网络不是简单「断网或全开」：每个 VM 走显式域名白名单，仅允许 HTTP/HTTPS 出站，内网地址会被拦截。

-

密钥不进 Guest：VM 里只有占位符，出站到被允许域名时再由 Gondolin 把真实值写进 HTTPS 请求，Agent 看不到明文。

这对权限模型是一个很好的补充：Roam 负责决定「哪个会话被允许使用哪台 Machine」，Machine 本身再负责「这台机器里究竟隔离了什么」。Mac Apple Silicon、Linux x86_64 等有各自的后端要求（如 Hypervisor.framework 或 KVM），Windows 目前不在这个插件支持范围内。多人试玩阶段，更稳妥的做法仍然是把它放在一台专用或隔离的机器上，别直接开放主力工作机的整个用户目录。

## 9.2 数据留在你的机器上，远程访问只是接入方式

Roam 默认只监听 127.0.0.1（默认端口 8799），会话、文档和卡片数据都存在运行 Pi Server 的那台机器上。桌面 App 本质上也是同一套 Web 页面的薄封装，手机浏览器能打开，不代表官方云端替你存了一份会话。

要在外面用手机接着干，有两条路：

-

自己组网：WireGuard、Tailscale 或自建 VPN/隧道，把家里的机器安全暴露给手机。

-

用官方 Radius Roaming：让 Radius 帮助转发连接。官方发布公告写的是 Public Alpha 期间 Roaming 免费；Radius 作为整体是可选服务，模型推理费用另算，也可以完全不用 Radius 而接自己的模型 Provider 和隧道。

如果自建反向代理对外提供访问，README 里有几个很具体的安全细节：

-

代理必须正确传递 Host 并支持 /chord 的 WebSocket Upgrade，同时在 Pi 侧配置允许的公开 Hostname（--public-host）。Pi 不会因为请求带了 localhost 或某个未登记 IP 就把它当成本地可信请求放行。

-

Pi 假定 TLS 在反向代理处终止，代理到 Pi 这一段如果是跨机器明文 HTTP，登录 Token 也会明文经过，所以这一跳必须放在私有网络或加密隧道里。

-

反向代理前面的登录、限流只是外层门槛，绕过代理直连后端端口就可能跳过它，因此后端端口本身要用防火墙限制来源。

认证方面，Pi Roam 的登录 Token 服务端只存哈希，不用 Cookie 维持会话；Owner Link 是一次性链接，默认 10 分钟有效，被邀请人走邀请页兑换角色。手机能不能连上，最后取决于两件事：跑 Server 的那台电脑没休眠，而且网络能连回去。

# 十、结语：Roam 真正值得借鉴的三层分工

看完源码，Pi Roam 最有价值的并不是「做了个能多人聊天的网页 IDE」，而是把三件经常被混在一起的事拆开了：

-

Chord 管对象和应用组合：谁拥有状态、谁能持有引用、增量怎么同步、插件换了代码之后旧调用怎么排空。

-

Durable 管 Agent 执行语义：任务 Checkpoint、崩溃恢复、消息排队与 Steer、Compaction 和 Hooks，不把模型循环绑死在单次 HTTP 连接上。

-

Machine 与 Tick 管执行边界：Thing 权限决定人和 Agent 在系统里能碰什么对象，Work / Use 决定能否使用某台机器，真正抗风险的文件和网络隔离再交给 VM 或沙箱。

这三层拆开之后，「让 Pi 现场写一个看板，再让同事点按钮派活」才不是一个脆弱的 Demo，而是一条每一层都有明确责任人的链路。

当然，它现在仍是 Alpha。配置体系和 Pi CLI 尚未对齐，Worker 按需启停有冷启动成本，第三方 Server/Worker 插件默认可信，Schema 迁移只能向前，Shell 原生沙箱也还要依赖 Gondolin 这类补充方案。把它当成一个观察「下一代可自修改 Agent 工作台」的开源样本，或者搭一台隔离机器深入折腾，比直接迁团队核心业务进去更合适。

-
-
-
-
-
-
-
-

```
`参考资料``
``Pi 官方仓库（Monorepo）：``https://github.com/earendil-works/pi``
``
``Pi Roam 源码目录 apps/roam：``https://github.com/earendil-works/pi/tree/main/apps/roam`
```

AITutor 福利：AITutor 每个人的 AI 原生学习伙伴，业界最丰富 AI 实践和案例，4600+ 门多模态 AI 课程、7×24 小时 AI 导师已全面开放，快来免费体验吧。

-

打开 AITutor，新一代 AI 原生学习伙伴：www.aiaitutor.com

-

在首页输入「Jev」，就能看到更详细、更丰富的案例

-

包含图文、视频、播客、闪卡、代码、测验等 9 种学习模态

扫码直达官网：

![AITutor 官网二维码](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSl6ygicb8XDGrAhyEcxua8DDTuhwc87huGeoPuTt6oQoZczEOw3IUwPicvFKgFIjSoMZs33iccqWwfTszxBeXymMa1KibmtQBAeiaLs/640?wx_fmt=png&from=appmsg&watermark=1&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=1)

十一、加我微信

扫码加我👇有很多不方便公开发公众号的我会直接分享在朋友圈，欢迎你扫码加我个人微信来看👇

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/9TPn66HT932CA5vRKoEicwdIRpxfia2HPNKQIQ2zDewhkTg0AvajwLYcvlsJC3Dsa28Gjq3wIVpPichA8loOTfPRw/640?wx_fmt=other&from=appmsg&wxfrom=5&wx_lazy=1&wx_co=1&tp=webp)

加星标★，不错过每一次更新！

⬇戳”阅读原文“，立即体验 AITutor

#迭进 #AIEvoLoop #Pi #Roam #AITutor #AI学习 #AI
