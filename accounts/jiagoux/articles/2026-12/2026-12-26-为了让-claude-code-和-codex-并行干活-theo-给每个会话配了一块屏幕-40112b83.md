---
schema_version: 1
article_uid: jiagoux:2026-12-26:40112b83
account: jiagoux
title: 为了让 Claude Code 和 Codex 并行干活，Theo 给每个会话配了一块屏幕
source_url: https://mp.weixin.qq.com/s/YQQZxxPtz5blvrPOZ8YgZw
published_at: '2026-12-26T22:38:02+08:00'
collected_at: '2026-12-27T10:20:02+08:00'
archived_at: '2026-12-27T10:20:06+08:00'
author: 若飞
digest: ''
content_hash: sha256:65994a5e780fe9bf46960f94d8e1fe55ab53e24fa2585bd41093fd5eae7e34c5
short_hash: 40112b83
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

周三下午，管理后台的筛选菜单被表格挡住了，另一个分支的登录流程也等着联调。你让 Claude Code 修菜单，顺手截张图回来验收，另一边让 Codex 跑一遍登录跳转。

两个分支各有一个 Git worktree，服务也分别跑在 `3000` 和 `3001` 端口。你切回架构文档，没过多久，Claude Code 把截图发了回来。表格倒是清清楚楚，菜单呢？

原来，左边刚把菜单展开，右边的 Codex 就点了一下登录页的邮箱框。**两个 Agent 共用一块桌面**，焦点一转到右边，左边的菜单就收起来了。

![谁关了下拉菜单？](https://mmbiz.qpic.cn/mmbiz_png/Fnx2G2wYdEJtpIIbPibVIF3J0agcMYUfZoXe9icL07HeRsuJCSWYqFBXXTLd4AvQUDqDO1Lb2GL4VQic69vFdNuwN5ktibibcicibQPtXk9SVV4VJ8/640?from=appmsg)
谁关了下拉菜单？

如果每个会话都有自己的屏幕呢？

12 月 26 日凌晨，T3 Code 的作者 Theo Browne 发布了 **t3os**。它能把一台闲置的 x86_64 电脑变成 Agent 专用工作机。机器不用接显示器，哪个会话需要操作桌面，系统就给它开一块虚拟屏幕。

开发者 iamshadmantaqi 在 Hyper-V 虚拟机里试了试 t3os 0.0.4，又碰到一件怪事。

会话 A 在 `:101` 上请求打开 One，B 在 `:102` 上请求打开 Two。**两个窗口都出现在 `:101` 上**，`:102` 一片空白。

## 并行自测的三个关键点

- **Chrome 按目录找实例。**

 两块屏幕共用一个 Chrome 用户数据目录，第二个网址就可能被第一个浏览器接走。

- **验收要看页面。**

 分开目录后，窗口开对了，网页却可能被首次启动弹窗拦住。回归测试得照着 Agent 日常用的命令跑。

- **分屏防误操作。**

 t3os 按需创建桌面，回收时还得清掉旧进程和缓存。各会话共用系统账号，只适合跑彼此信任的任务。

## Chrome 为什么串屏？

B 的环境变量 `DISPLAY=:102` 没错。奇怪的是，同一个网址，用桌面工具 `open_url` 能开在 B 屏上，换成 `launch` 执行 `google-chrome` 就跑去了 A 屏。

B 的服务日志里有这样一行。

```
`Opening in existing browser session.`
```

Chrome 找到了一个已经在运行的浏览器，把网址交给了它。

![B 的网址去了 A 屏](https://mmbiz.qpic.cn/mmbiz_gif/Fnx2G2wYdEIqUZ3aCUT1V7ugmk497YfVSicrzXy9Vv1KRZI1CPAoo8GfqbibOOYhLBFV4E3rjEHkD91eicD2vBM2mQx6jSSz1ZFtB2eYqQZelQ/640?from=appmsg)
B 的网址去了 A 屏

橙点代表 B 请求打开的网址 Two。接收它的 Chrome 一直连着 A 的屏幕 `:101`。

平时在自己电脑上开着 Chrome 查资料，终端里再敲一遍命令打开本地链接，它不会弹一个全新的独立软件，而是在已有窗口里多开一个标签页。人坐在显示器前觉得体贴；可把两个终端搬进两块隔绝的虚拟屏幕后，这份“体贴”就成了串台的源头。

从 Chromium 的 `ProcessSingleton` 源码可以看到，在 Linux 上，**Chrome 靠用户数据目录查找已有实例。**这个目录就像一个抽屉，里面放着书签、历史记录和登录 Cookie。

第一个 Chrome 在 `:101` 上启动时，会在用户数据目录里留一个指向临时通信套接字的符号链接。等 Agent B 在 `:102` 上拉起第二个 Chrome，新进程一看大家用的是同一个抽屉，就顺着链接找上第一个进程，把工作目录和包含网址的参数发过去；对方确认收下，新进程直接退出。B 身上的 `DISPLAY=:102` 从头到尾没跟着传过去，真正画窗口的仍是连在 `:101` 上的浏览器。

回头看 t3os 0.0.4 的两个入口，差别就藏在启动参数里。内置工具 `open_url` 按屏号配了独立抽屉（`--user-data-dir`）：

```
`~/.cache/t3os/spaces/1/chrome
~/.cache/t3os/spaces/2/chrome`
```

而 `launch` 工具是直接让 Bash 去跑 `/usr/local/bin/google-chrome`。0.0.4 版（提交 `dcbf156`）的包装脚本只管补窗口最大化参数，没管用户数据目录。两个会话共用同一个 Linux 系统账号，两边都没传目录，一头全扎进了默认的 `~/.config/google-chrome`。

一些 Electron 应用和 IDE 也有单实例机制。遇到类似的串屏问题，先查它靠什么识别已有实例。如果也靠用户数据目录，就得逐一核对**每个启动入口**用的目录。

## 窗口开对了，网页没加载

病根找得准，社区两小时内就交出了第一版补丁（PR #77，提交 `cb6253d`，开发者 ohne-b）：让 `google-chrome` 包装脚本检查 `DISPLAY` 是否属于 `:101`～`:199` 且对应缓存目录存在，调用方没指定目录时就自动补上与 `open_url` 一致的 `--user-data-dir`。

ohne-b 照着原报告里的复现命令在 QEMU 虚拟机里跑了一遍（下面用 `$url` 代指本地地址）：

```
`google-chrome --no-first-run "$url"`
```

修复前，第二次启动后 A 的窗口变成 Two、B 空空如也；修复后 A 是 One、B 是 Two，再用 `open_url` 在 B 上开第三页也确认共用了同一份配置目录。

### 少了一个启动参数

另一位开发者 narekntm 在 Proxmox 虚拟机里给 t3os 0.0.5 合入第一版补丁，复测时多试了一步。他去掉 `--no-first-run`，直接跑 Agent 平时用的命令。

```
`google-chrome "$url"`
```

**窗口 5 次都开对了，目标网页却一次也没加载。**

启动条件

目标网页成功加载

打补丁前，默认目录已用过

5 次里 5 次

第一版补丁 `cb6253d`，每次新目录

**5 次里 0 次**

补丁再加上 `--no-first-run`

5 次里 5 次

挡在前面的是 Chrome 的《附加服务条款》弹窗。默认目录早就用过，条款也点过了。分屏后，每个会话都拿到一份全新的用户数据目录。对 Chrome 来说，**每个新目录都要走一遍首次启动流程**。

写过后端接口或端到端测试的人对这种坑太熟了：测试脚本里顺手加了个跳过鉴权或跳过引导页的开关，本地一片绿灯，合上线以后真实请求没带那个开关，全被拦在了门口。最初那条复现命令刚好带了 `--no-first-run`，顺着它验证，把普通命令会被欢迎页卡死的盲区遮得严严实实。

翻到两个 Issue 和 PR 末尾，还有个带点科幻幽默感的小花絮：发现并整理问题用的是 Claude Code，第一版补丁是 Codex 写的，后续修补又回到 Claude Code，两边跑的都是 T3 Code；最后维护者账号点评并推了两笔提交，开头还标着“Claude Opus 5.6 代 Theo 回复”。几个 AI 围着“怎么让我们自己别抢同一个浏览器”报 Bug、写补丁、做 Review 确实飞快，但揪出“复现命令和日常敲法差了一个开关”，靠的仍是贴近日常用法的交叉复测。

### 让启动脚本补参数

当天中午发布的 t3os 0.0.6 正式合入了修正版。我们按上游回归测试思路，把三版包装脚本（`0.0.4`、`cb6253d`、`0.0.6`）最后的 `exec` 换成打印参数，用模拟活跃屏幕列表在本地跑了 **21 组启动参数测试**。

0.0.4 只补了 `--start-maximized`；`cb6253d` 只看磁盘目录存在就补 `--user-data-dir`（目录残留且屏幕已关时会误注入，也漏了首次运行参数）。

0.0.6 才做到先问后台核对屏幕是否活跃，再把 `--user-data-dir`、`--no-first-run`、`--no-default-browser-check`、`--password-store=basic` 一次补齐，同时对自定义目录、无头模式和 `:99` 主屏保持原样。

这 21 组测试只检查参数。

网页能不能加载，维护者另在 Ubuntu 26.04 容器里做了实测。用不带额外参数的 `google-chrome <url>` 连测 40 次，**40 次全部加载成功**。ohne-b 也在容器用 Chrome 159 复测通过，最终 PR 跑过了 157 项测试、ShellCheck 和私有检查（防火墙测试跳过，未做整机安装测试）。

这次漏测就差一个开关。启动脚本负责补齐参数，**回归测试照着 Agent 日志里的原命令跑**。如果测试脚本替它加上了 `--no-first-run`，这次故障就复现不出来了。

## 旧电脑怎么跑多个 Agent？

早先拆 OpenAI 的 Codex Sandbox 时，我们聊过主力机上的操作系统沙箱和网络代理。t3os 把最外层的防线直接外推到了物理机外壳——机器上不登个人邮箱、网银和密码管理器，公网只留密钥 SSH 和 Tailscale（防火墙放弃管不住 Docker 暴露端口的 `ufw`，改用简洁的 `nftables`）。

### 装机前，先认准硬盘

**安装 t3os 会清空目标硬盘**，旧资料得先腾出来。

不用对着长文档手动初始化，直接把仓库里的 `PLAYBOOK.md` 交给主力机上的 Agent。它扫描本机网络与 SSH 公钥，先列出一张“要抹掉哪块盘、要复制哪些凭证”的确认清单，等你点头才校验 SHA-256 哈希（`t3os-packages.squashfs`）打出专属启动盘。**检测到多块内置硬盘时，安装程序会拒绝擦盘。**

装机界面（`screen.sh`）也抛弃了黑压压的滚动日志，改成带固定错误码的黄红状态条，底下直白印着：“看不懂？拍张照发给你的 Agent。”

### 为什么选 Ubuntu 和 XFS？

Theo 自嘲这是“堆在 Ubuntu 上的一坨草台脚本”，坦白按个人审美更爱 Nix、CachyOS 和 zsh/fish，但在多套系统跑过超过 1 万亿 Token 后（据其个人自述），还是选了最朴素的 Ubuntu 26.04 Server 加 Bash——一线体感上模型对标准 GNU 工具链最熟，不会像在 Mac 上那样动不动撞 BSD 参数报错，同时解除了 Ubuntu 对 Chrome/Electron 沙箱的默认拦截，并保留双内核便于遇硬件兼容问题时一键回退。

存储上，早期试过用 VDO 压缩去重，省了一半空间，普通写入和 Git 快照的耗时却涨到原来的约三倍。现在改用**单一 XFS 卷**存放项目、缓存和 worktree（去掉跨挂载让硬链接和共享数据块生效），把 T3 Code 状态库单独划进另一个卷防代码盘写爆拖垮编排器，`/tmp` 放磁盘防吃光内存。

机内关休眠、崩了自动重启、磁盘不加密，并开放免密 `sudo`——不过要分清三件事：免密 `sudo` 只管系统提权；经 SSH 跑 Claude Code 和 Codex 时，官方 README 说明仍会有 Agent 权限审批（T3 Code 按线程自选）；推文里的“权限错误归零”属于作者自家评测环境的结果。

### 虚拟屏幕按需分配

拔了显示器的机器为什么还要配屏幕？设计文档记了件啼笑皆非的真事：有回 Agent 经 SSH 传 Python 脚本丢了引号，Bash 把第一行 `import sqlite3, os` 当命令跑了——Linux 上刚好有条叫 `import` 的 ImageMagick 交互式截图命令，它立刻接管共享屏幕举着十字准星等人拿鼠标框选，机房没人，整块屏上的浏览器被冻了好几天。

现在，t3os 用 `import -window root png:-` 直接截取整块屏幕，无需手动框选。**分配屏幕前，普通命令行默认不设 `DISPLAY`**。误调交互式截图命令时，程序会报错退出。

看普通静态页可以先用无头 Chrome。真要看界面或人工登录时，才需要一块虚拟屏幕。

![一块虚拟屏幕的生命周期](https://mmbiz.qpic.cn/mmbiz_png/Fnx2G2wYdEL4Ev15l8aHmPQRTX4ic5rjyyn3urDRsPB6NKlztib7Vfh6WibsygibIImHWQHdc4vBnh2TW82IJ6vNqx2icHKGV9zQiacjIUgaDKqqY/640?from=appmsg)
一块虚拟屏幕的生命周期

屏幕跟着桌面 MCP 和守护进程之间的连接走。同一会话新开的终端可以沿用这块屏幕。

首次调用桌面 MCP（`desktop_mcp.py`）时，守护进程 `t3os-spaced` 为当前会话拉起独立的 Xvnc（`:101`～`:140`）和 Openbox，放进有内存上限的 `systemd` 用户切片（`t3os-space-N.slice`）。控制连接一断，后台就开始回收这块屏幕。

人通过 Tailscale 连 VNC，默认只能看。想接管键鼠，按 F8 打开菜单，在 `Options → Input` 里关掉 `View only`。

还有两个细节很容易漏掉。

- **没人看，屏幕也要刷新。**

 TigerVNC 1.15 在没人看屏幕时会把帧时钟降到每秒 1 帧，靠帧刷新的图形应用像卡死一样。源码专门写了 `keep_awake` 本地连接，走完密码握手就默默挂着、从不请求画面更新，开销极低，纯粹假装“有人在看着”哄 Xvnc 保持清醒。

- **新终端怎么找到原来的屏幕？**

 守护进程把控制套接字放在 `/tmp/t3os-spaces/ctl.sock` 而不是 systemd 用户总线，因为 Codex 跑 MCP 服务时默认套着沙箱，拦住了用户总线却放行了 `/tmp`。按会话 ID 记录屏号的文件也放在 `/tmp/t3os-spaces/by-key/` 下，Agent 新开终端时启动脚本（`agent-shell.sh`）去查出 `:101` 再导出 `DISPLAY`（同时挂在 `BASH_ENV` 与 Claude Code 会话启动钩子上双兜底）。

### 自动更新，重启由人决定

Claude Code 和 Codex 每小时自动更新，安全补丁、Chrome 和 Tailscale 每天更新。**更新不会触发整机重启**，新内核等下次重启才生效。不过，Tailscale 自身更新时会重启服务，走它的 SSH 连接可能中断。

升级 t3os 自身不靠死板脚本，而是直接让机器上的 Agent 跑 `t3os update` 读新版发布说明、对照本机改动、备份到 `/var/lib/t3os/backup` 并经你点头后执行；日常巡检靠只读命令 `t3os doctor` 一眼扫 `FAIL`。

## 屏号复用，旧数据怎么办？

上图里有个看似多余的动作。回收 `:101` 时已经删过缓存，为什么再分配时还要删一遍？

假设 Agent A 在自己的终端里启动过 Chrome。这个进程在屏幕的 `systemd` 切片之外，停掉切片后，它可能还在退出。后台刚删完目录，旧 Chrome 又往里写了文件。下一位拿到 `:101` 的 Agent，就有可能读到上个会话留下的 Cookie。

t3os 0.0.6 在三个地方做了检查。

- **回收时查进程。**`sweep`

 找出切片外仍在使用这块屏幕的进程，跳过共享的 `tmux: server`。发信号前，先用 Linux `pidfd` 锁定进程，再读 `/proc/<pid>/stat` 核对启动时间，避免 PID 被复用后误杀新进程。

- **再分配前查目录。****旧目录删不干净，就跳过这个屏号。**
- **启动 Chrome 前查屏号。**`xvfb-run`

 从 `:99` 起找空号时也可能选中 `:101`。包装脚本会查 `t3os-space list`，确认屏幕归 t3os 管理，再指定用户数据目录。维护者测得这一步约需 45 毫秒。

更隐蔽的一幕，藏在社区还在讨论、**截稿时尚未合入的 PR #132**（Issue #80）里：开发者模拟截图刚拍完 `:101`，X 服务挂掉重建，结果不仅可能把旧图（`:101`）配给新屏提示（`:102`），新屏幕甚至可能**还叫 `:101`**。只比屏号根本看不出换了生命周期，补丁必须连同守护进程连接在内的完整状态一起比对，换了屏就直接报错重截。

回到上面几个例子，同一个标识背后，实际要核对的东西各不相同。

相同标识

可能的变化

核对方法

PID

进程已换

用 `pidfd` 和启动时间确认进程

屏号

屏幕已重建

连同控制连接一起核对（PR #132 提案）

缓存路径

旧数据回写

回收时清进程，分配前再清目录

Chrome 命令

网址被其他实例接走

查实际启动入口和用户数据目录

## 谁能读到登录凭据？

两个 Agent 各用一套键鼠，各有一份 Chrome 目录。可要是 A 直接去读 B 的目录，系统会拦吗？

![t3os 隔开了什么，没隔开什么？](https://mmbiz.qpic.cn/sz_mmbiz_png/Fnx2G2wYdEKICfibEYdp6tXP3IpDfR74uoNfpAvkEFVMCj7QHDHVgzhoO3MAUMMhib3uwEJCqpNiaCcQk87jW5hgquVDQOvAuicnS0b19ahaGwQ/640?from=appmsg)
t3os 隔开了什么，没隔开什么？

据 t3os v0.0.6 安全说明与源码整理。图中两份 Chrome 目录都归同一个 Linux 用户所有。

不会。**屏幕分开了，系统账号仍然共用。** 所有 Agent 都能免密使用 `sudo`。一旦某个 Agent 被网页里的恶意提示词诱导，它就可能读到其他任务的文件和凭据。需要彼此保密的两家客户后台，不适合放在这台机器上跑。

即便只考虑浏览器串屏，也得看实际启动入口。0.0.6 修的是 `/usr/local/bin/google-chrome`，直接调用 `/usr/bin/google-chrome-stable` 会绕开包装脚本。在 narekntm 的测试虚拟机里，系统默认浏览器指向后者，连 `xdg-open` 也绕过去了。

## 四种运行环境怎么选？

前两天聊到 Claude Code 作者 Boris 的工作流。他曾经同时跑了太多 TypeScript 编译器，把笔记本跑崩了。后来，除了必须在本机跑的任务，他把工作都搬到了云端。Theo 则把任务留在了自己手边的另一台电脑上。

方案

隔离方式

适合场景

主力机 + 沙箱/容器

边界在命令或容器；多用无头浏览器；抢主力机算力

只有一台电脑、强依赖本机工具链或单任务干净环境

云端线程（如 Projects）

每次运行独立云端沙箱；平台托管免运维，不抢本机

追求多分支异步协作、需隔离互不信任任务，接受持续算力开销

无头 Mac mini

整台专用 Mac；默认单块共享桌面；不抢主力机

离不开 Xcode 与苹果生态原生构建

t3os（闲置 x86_64 PC）

整台专用 Linux；每会话动态虚拟屏与目录；机内同账号免密 sudo

高并行 Web/Linux 开发与 GUI 自测，仅跑可信任务（早期 Alpha，无 ARM/加密/快照）

Theo 在发布帖里晒了自己的内部自测数字：相比 macOS，工具调用错误减少超过 70%，权限错误归零，UI 类任务最高快到 2 倍，并行 Agent 最高到 3 倍。目前还没有同任务、同模型、同预算的第三方基准，这些数字当作作者自家机器的体感参考就好。

比那几个倍数更直观的，是两台电脑的分工。人留在主力机上写文档、聊需求、审方案，Agent 在另一台机器上跑构建、起服务、点浏览器。

t3os 0.0.6 还在早期 Alpha 阶段。Theo 在 README 开头就写道，“**如果你只有一台电脑，别用它**。”

大多数人今天不用急着找旧硬盘刷机，但这一圈拆下来的工程经验明天就能用进自己的工作流：所有浏览器入口统一配独立目录和首跑参数、回归测试原样保留日志真实命令、资源池复用别只信表面编号、动手前先分清“防踩脚隔板”还是“防越权安全墙”。

回到开头那个周三下午。等你改完架构文档抬头看一眼两块屏幕：左边 `3000` 端口上，Claude Code 点开的下拉筛选菜单稳稳展开着，表格没再遮住它；右边 `3001` 端口上，Codex 的登录回调页也真真切切加载了出来，没卡在服务条款弹窗里。

不用再跟 AI 抢自己的鼠标，也不用猜哪边是不是悄悄串了台——**窗口开对了，网页也真的打开了**，多 Agent 并行到这一步，才算真正替人省了心。

## 参考资料

-

Theo Browne，t3os 发布帖（https://x.com/theo/status/2136532744041607632）

-

t3os，设计文档 Why agents need a different machine（https://github.com/pingdotgg/t3os/blob/v0.0.6/docs/why.md）

-

t3os，README、日常使用与安全说明（https://github.com/pingdotgg/t3os/tree/v0.0.6/docs）

-

iamshadmantaqi，Issue #51：Chrome started with a command opens on another agent's screen（https://github.com/pingdotgg/t3os/issues/51）

-

ohne-b，PR #77：Chrome 启动脚本修复、复测与维护者评审说明（https://github.com/pingdotgg/t3os/pull/77）

-

narekntm，PR #77 首次启动三组对照测试记录（https://github.com/pingdotgg/t3os/pull/77#issuecomment-8080760537）

-

t3dotgg（Claude Opus 5.6 代答），PR #77 维护者修订与 40 次容器复测记录（https://github.com/pingdotgg/t3os/pull/77#issuecomment-8082497530）

-

Chromium，Linux 用户数据目录说明（https://chromium.googlesource.com/chromium/src/+/main/docs/user_data_dir.md）

-

Chromium，ProcessSingleton 源码（https://chromium.googlesource.com/chromium/src/+/main/chrome/browser/process_singleton_posix.cc）

-

t3os，v0.0.6 桌面服务、Shell 脚本、装机画面与 Chrome 包装脚本（https://github.com/pingdotgg/t3os/tree/v0.0.6/stick）

-

t3os，Issue #80，屏幕切换时的截图竞态（https://github.com/pingdotgg/t3os/issues/80）

-

t3os，PR #132，屏幕更换后的截图校验提案（https://github.com/pingdotgg/t3os/pull/132）

-

t3os，Alpha Release 0.0.6 版本说明（https://github.com/pingdotgg/t3os/releases/tag/v0.0.6）

-

Debian 手册，xvfb-run(1)（https://manpages.debian.org/trixie/xvfb/xvfb-run.1.en.html）

如喜欢本文，请点击右上角，把文章分享到朋友圈

如有想了解学习的技术点，请留言给若飞安排分享

因公众号更改推送规则，请点“在看”并加“星标”第一时间获取精彩技术分享

·END·

**相关阅读：**

- 拆开 T3 Code 和 Orca：跨 Harness 多 Agent 编排器怎么设计？
- Claude Code 作者 Boris 公开了新工作流，这一年到底变了什么？
- Codex Sandbox 完整公开，OpenAI 怎么在本机给 Agent 限权？
- Google 的 1,300 次实验：AI 自测全绿，真就能放心交付吗？
- WebMCP来了，AI Agent 的浏览器交互要变了

版权申明：内容来源网络，仅供学习研究，版权归原创者所有。如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

架构师

我们都是架构师！

![图片](https://mmbiz.qpic.cn/mmbiz_png/Fnx2G2wYdEI3lkoUksorSy6AmJ4fibkxuia9Xcc69VIuHxVibiaJLaEP1exrZicwZOlQP8OcS8dsUYrazekJ1zciblaWPSFxgr0AZ4Yn9pAr3vVQ8/640?from=appmsg)

关注架构师(JiaGouX)，添加“星标”

获取每天技术干货，一起成为牛逼架构师

技术群请加若飞：1321113940 进架构师群

投稿、合作、版权等邮箱：**admin@137x.com**
