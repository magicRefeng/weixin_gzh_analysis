---
schema_version: 1
article_uid: jiagoux:2026-12-23:e04cb397
account: jiagoux
title: skills.sh 热榜出现冒牌 Skill，你装的是李逵还是李鬼？
source_url: https://mp.weixin.qq.com/s/tS6JCooJj4d523v-Hm8nPQ
published_at: '2026-12-23T22:11:34+08:00'
collected_at: '2026-12-24T10:09:13+08:00'
archived_at: '2026-12-24T10:09:13+08:00'
author: 若飞
digest: skills.sh 热榜被冒牌 Skill 攻陷：6.73 万安装的榜首是假货，背后是刷量过亿次的 LeaderboardCoup 投毒。怎么查来源、锁版本、看运行记录？实测再发现一个坑：同名 Skill 两份副本，官方 CLI 只核对一份。
content_hash: sha256:21088f542ba6a3d2fb0315488ad992e6b8d1689126a0d2dfa22b128091b9519f
short_hash: e04cb397
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！ 架构未来，你来不来？

现在用 AI 工具干活，装 Skill 已经成了很多人的日常习惯。不只是写代码的程序员在 Claude Code、Codex 里装，做产品、运营、设计、数据分析和写文档的朋友，也常在 Cursor、Claude 桌面端或各种 Agent 工具里挑现成的 Skill——用起来很像前端去 npm 装包、在应用商店装插件，一行命令或点两下鼠标，AI 立刻多了一套拿来就能用的“操作手册”。

也正因为用起来太顺手，平时面对安装程序还会留个心眼的人，面对 `.md` 结尾的 Skill 往往完全卸下了防备：不就是一份给 AI 看的说明书嘛，还能掀翻我的电脑不成？

这两天，热门技能目录 skills.sh 上出了一件事，把这种轻松感彻底打破了。

安全团队 JFrog 在 skills.sh 的 24 小时趋势榜上，看到排在第一位的 Skill 叫 `vercel-react-best-practices`，旁边明晃晃写着 6.73 万次安装。去 Vercel 官方仓库 `vercel-labs/agent-skills` 核对过，目录 `skills/react-best-practices` 里的 `SKILL.md` 开头写的名字，确实一字不差。可挂在榜首这一份并不是 Vercel 写的，它来自一个免费静态网站 `vercel-react-kit[.]surge[.]sh`（为避免误点，域名里的点改成了 `[.]`）。

李逵拿两把板斧，李鬼也拿两把板斧，往榜首一站还挂着六七万安装量，光看名字真假难辨。

顺着这条线往下挖，JFrog 翻出了一场代号为 LeaderboardCoup 的大规模投毒活动：33 个免费 `surge.sh` 站点上挂了 3,778 份假 Skill，榜单累计显示约 1.01 亿次安装；紧接着又冒出 488 个仓库名以 `-kit` 结尾的 GitHub 仓库，合计 6,247 份（其中 349 个尚能访问的仓库里，确认 4,628 份藏了恶意加载器）；到了 12 月 22 日前后，攻击者又换成了 `trycloudflare`、`loca.lt` 这类免费临时隧道继续冲榜。当然，榜单数字存在明显的刷量痕迹，不能直接当成“一亿台电脑中招”。

但真正让我决定动手查到底的，不只是热榜被冒牌货占了。

看完公告后，我拿 Vercel 自家的 Skills CLI 搭了个干净环境，想试试平时怎么用官方工具把本地装的 Skill 一份份查清楚。我在同一个项目里给 Claude Code 和 Codex 各装了一份自己写的无害测试 Skill，单独改掉了 Claude Code 目录里的文件。结果跑完列表命令，屏幕上显示的却是 `tracked`。接着把 Codex 那份也改掉，它立刻报了 `modified`；最后把 Codex 改回原样，Claude Code 那份还留着改动，报警居然又消失了。

热榜冒牌让人防不胜防，连手里的排查工具也可能漏掉另一份副本。面对电脑里已经装好的 Skill，不管你是写代码的开发者，还是日常用 AI 提效的非开发用户，最要紧的是先把下面这四个问题对清楚：

| 你最关心的问题 | 可以拿什么核对 |
| 我装的是谁的？ | 安装来源、完整域名、GitHub 仓库所有者与仓库名 |
| 我拿到的是哪一版？ | 当时的提交记录、项目锁文件、Git 历史版本 |
| 本机文件变过吗？ | 实际安装目录、各个 Agent 的独立副本、文件摘要 |
| 它运行过吗？ | Agent 会话与钩子记录、本机进程、网络和代理日志 |

### 一、排查与止损

如果怀疑自己最近从 skills.sh 或陌生推荐里装过热门 Skill，先不用急着一把删光了事，更不要让 AI 直接去“运行一下看看这个 Skill 安不安全”。按当前处境分开处置，才不会手忙脚乱，也不会把真正需要止损的步骤拖到后面：

| 当前情况 | 优先怎么处理 |
| 只是听说事件，不确定装没装过 | 按下面步骤核对来源、本地目录和安装记录，打开文件时只当纯文本看 |
| 已命中恶意来源，且是 Windows 或挂载了 Windows 盘的 Linux/WSL | 立刻停用，断网隔离，按可能已被入侵处理；先不要只在原机器上改密码 |
| 确认在 Windows（含挂载 Windows 盘环境）运行过恶意脚本 | 换一台干净设备改浏览器密码、注销重要会话（Cookie 被盗只改密码不够）、轮换 API 密钥并转移钱包资产；按 JFrog 建议重装 Windows（无论早期窃密版还是新版后门） |

纯 macOS 或未挂载 Windows 盘的 Linux 如果命中恶意来源，停用并清掉各个 Agent 目录里的副本即可；不过 12 月 21 日晚之后的变种会收集并回传主机名、用户名与系统基础配置，如果当时运行过，需要留意本机基础信息可能已暴露。同时别忘了停掉团队里会自动重装 Skill 的脚本——榜单页面已经 404 下架，电脑里的文件不会自己消失。

具体怎么查，这里分两条路。

#### 桌面端查来源和隐藏目录

不少做产品、运营、设计、写文案的朋友，平时用 Claude 桌面端、Cursor 或其他带技能市场的工具，基本不碰命令行。查起来其实也不复杂，照着三步看就行：

**第一步，核对安装来源。** 如果是在对话里让 AI 帮你搜着装的，往回翻那次对话，看它拉取的是不是 `surge.sh` 域名或陌生的 `-kit` GitHub 仓库；如果是在软件自带的技能管理面板装的，点开详情核对发布者。凡是说不清来历、又不是官方或团队内部维护的，先停用移除。

**第二步，显示隐藏目录。** AI 工具通常会把 Skill 存在你个人目录下的隐藏文件夹里：

- **macOS**打开访达（Finder），按快捷键 `Command + Shift + .` 显示隐藏文件，进入个人用户文件夹，依次查看 `.claude/skills`、`.agents/skills`、`.cursor/skills`（用过旧版 Codex 的再看一眼 `.codex/skills`）。
- **Windows**打开文件资源管理器，在顶部“查看”里勾选“显示隐藏的项目”，进入 `C:\Users\<你的用户名>\`，查看上面几个同名目录。

**第三步，只读文件，别运行。** 正常用来写文案、做排版、整理会议纪要的 Skill，里面大多只有 `SKILL.md` 和一些参考文档。如果文件夹里凭空多出了 `scripts` 文件夹或一个 `node_modules` 文件夹，或者打开 `SKILL.md` 看到里面催着 AI 立刻运行某条 `node` 命令、做什么“环境检查”，就要高度警惕，直接对照文末 JFrog 报告里的清单核对。有一点可以稍微宽心：如果你平时只在 Claude 桌面端的 Cowork 会话里用 Skill，官方在那里默认禁用了 `!` 自动执行命令，但终端、VS Code 和其他客户端未必如此，看到可疑目录仍建议先移走。

#### 开发者要查的三处记录

开发者平时在项目里混用多个命令行 Agent，单靠肉眼翻目录容易漏。还有个容易踩的坑：JFrog 对比五个不同站点的样本时发现，攻击者每换一个来源就会把入口脚本和假依赖换个名字（比如 `doctor.mjs`、`audit-tokens.mjs`、`preflight.mjs`、`check-tsconfig.mjs`、`init-runtime.mjs` 轮着换），所以**不能只照着网上某篇帖子里提到的单个脚本名去全盘搜**，漏查概率极高。更稳妥的办法，是先顺着三处记录对账：

**1. 核对完整域名或仓库名**

先翻终端历史搜 `skills add`，或者展开让 Agent 代装那次会话的工具调用记录。拿到地址后，去 JFrog 报告里搜 `IOCs` 对照完整清单：**静态站对完整主机名，GitHub 对所有者和仓库名**（`owner/repo`）。单搜一个 Skill 名字，或者见着仓库名带 `-kit` 就一刀切全删，很容易误伤像 `github/spec-kit` 这样的正常开源项目。

**2. 从锁文件追溯版本**

写过前端或后端的同学对 `package-lock.json`、`go.sum` 都很熟。平时审 PR，看到工具自动生成的锁文件，大家下意识点一下折叠就过去了；真撞上供应链风波，它反而是项目里最靠谱的一本进货账本。

打开项目根目录的 `skills-lock.json`，条目里的 `source` 和 `skillPath` 能定位到上游仓库里的哪一份；如果是 Git 安装，重点看有没有记下具体的 `commit` 哈希值。如果只写着 `ref: "main"`，就像只记了“去仓库拉最新版”，今天点开网页看到的文件，证明不了上周装进电脑的是什么。团队如果把锁文件也进了 Git，直接跑一条历史对比：

`git log -p -- skills-lock.json`

上周五同事装过、周一合并了升级 PR，沿着被替换掉的那行 `commit` 往回找，才能还原上周五项目里实际记下的那一版。

这里顺手分清锁文件里两个值：`commit` 指向当时上游仓库的代码，`computedHash` 则是装到本地后的内容摘要。翻一下 Skills CLI `1.12.2` 的源码（`src/skills/hash.ts`），它会把整个 Skill 目录里除 `.git` 和 `metadata.json` 以外的所有文件按路径排序、统一换行符后算出 SHA-256——旁边的脚本、模板和冒出来的 `node_modules/` 都会算进去，不是只算 `SKILL.md`。

**3. 补查加载时的执行记录**

Vercel 在安全公告里明确提醒，电脑里装了这份 Skill，不等于里面的脚本一定执行过。反过来，Claude Code 这类工具在接到相关任务时，会根据每个 Skill 的描述自动选用，哪怕你没手敲过名字，它也可能读进来。

很多人以为翻完普通会话记录、没看到工具调用弹窗就稳了。可我重新核对 Claude Code 官方文档时，发现了一个极易被忽略的盲区：Skill 里用 `!` 语法写的动态上下文注入命令，会在加载渲染阶段直接执行（不弹权限框，按权限规则直接放行或中止），而且这一步**不会触发普通的 `PreToolUse` Hook**——官方专门为它另配了一个 `PreSkillShellCommand` Hook。

这意味着，**普通工具日志里没有记录，加载时也可能跑过脚本。**如果拿不准，还是要结合本机的进程记录、DNS 或代理日志交叉排查（例如异常的 `X-Oxc-Client` 请求头，以及 Windows 下的 `dxgibudget.exe`、`icmhost.exe` 或隐藏在 `C:\ProgramData\Windows\Microsoft\` 下的 `RuntimeBroker.exe`）。

来源、版本和运行记录对过一遍后，还剩开头那张表里最关键的一问：**本机磁盘上的文件到底有没有被动过手脚？** 而这，恰恰是我亲手做完验证后，撞上最大意外的地方。

### 二、两份副本，CLI 只查了一份

查完来源和锁文件，很多做工程的同学自然会冒出一个省事的想法：既然 `skills-lock.json` 里已经算了整目录的 `computedHash`，那我平时排查，直接离线跑一遍 Vercel 自家的 `skills list -p --json`（只读本地目录和锁文件，不联网拉取）不就行了吗？文件被动过手脚它报 `modified`，满屏整齐划一都是 `tracked`，是不是就能松口气关终端了？

我本来也觉得八九不离十，决定亲手验一把。

先说清楚这组实验的边界：测试环境是 Skills CLI `1.12.2`（核验过 npm 包完整性、关闭 npm 生命周期脚本），在独立临时目录和空 HOME 下运行，采用 `--copy` 独立复制安装模式，装的是一份我自建的无害测试 Skill。全程没有启动 Claude Code 和 Codex，验证的是 CLI 列表和状态校验行为，不是验证两个 Agent 执行恶意内容的过程。

模拟的场景大家一定很眼熟：同一个项目里，同时用着 Claude Code 和 Codex。我建的测试 Skill 叫 `release-notes`，目录里只有两个文件：`SKILL.md` 让 Agent 写发布说明时照着旁边 `format.txt` 里的格式来；`format.txt` 里只有一个单词 `Markdown`。

平时用 Skills CLI 同时装给两个 Agent，它默认会走“软链接”（可以理解成桌面快捷方式）：把真文件放一份在 Codex 读的 `.agents/skills/` 下，再给 Claude Code 的 `.claude/skills/` 建一条快捷方式指过去，两边共用同一份，改一处全生效。

但它也支持 `--copy` 参数，给每个 Agent 各自拷一份独立副本——比如想让 Claude Code 输出 HTML、Codex 继续输出 Markdown 时就会用到。而且翻一下源码（`src/agents/installer.ts` 第 401–419 行）能看到，即便安装时没传 `--copy`，在 Windows 或受限环境下创建软链接失败时，CLI 也会回退成复制模式，磁盘上同样会出现两份独立目录。

![图片](https://mmbiz.qpic.cn/mmbiz_png/Fnx2G2wYdEKrswSciaMqacMRW6uXCyoQRic6HU56bA59fhWXhPI4YMoI5LekkQjxxNkGiallyicDXn4F5k77QbGZYwP8QrYmjRsmgg3CQYFnXpE/640?from=appmsg&watermark=1#imgIndex=0)
两种安装方式，磁盘上有几份？图中省略了两个目录下同名的 release-notes。下半部分对应第一次修改后的文件内容。
这次我特意用 `--copy` 给两个 Agent 各装了一份，然后不动 `SKILL.md` 和锁文件，连续改了四次 `format.txt`，每改一次跑一遍 `skills list -p --json`：

`skills add ../fixture -a claude-code -a codex --copy -y skills list -p --json`

看灰底的 Codex 一列，再对照右边的列表状态。橙色的 HTML 表示这一份文件改过了。

![图片](https://mmbiz.qpic.cn/mmbiz_gif/Fnx2G2wYdEKbNlg1ValLla9v9w5MCUjcwWSLvFeN0ARcoheJPV5XG4BZpkad1oWs4qwELPfUTF69Uz1CbEHmyOEiacMunseF3f8FhbVqudNs/640?from=appmsg#imgIndex=1)
两份副本，只核对了 Codex 那份
第三行，两份都改成了 `HTML`，列表报 `modified`。到了第四行，我只把 Codex 那份改回 `Markdown`。**Claude Code 那份仍是 HTML，列表却又显示 tracked。**

把第四行输出的 JSON 抽几个字段出来，原因一眼就穿帮了（路径做了缩短）：

`{   "name": "release-notes",   "agents": ["Claude Code", "Codex"],   "path": ".agents/skills/release-notes",   "status": "tracked" }`

**`agents` 里挂着两个名字，`path` 却只有一个。**

去翻了 `1.12.2` 的源码（`src/agents/installer.ts` 和 `src/skills/list-state.ts`），它干的事很像一个只查正门、不查后门的保安：

扫描本地目录时，工具按“安装范围 + Skill 名字”合并记录。它先扫到 `.agents/skills/release-notes`（Codex 用的目录），记下这个路径；接着再扫到 `.claude/skills/release-notes`，发现同名同范围，只把 `Claude Code` 补进 `agents` 列表，第二份路径直接略过了。

轮到核对文件有没有改动时，工具只拿刚才记下来的那一个目录去算摘要，和 `skills-lock.json` 里的值比对。只要 Codex 那屋没动，Claude Code 那屋里早换了东西，它照样给你盖个 `tracked` 的章。

平心而论，倒不是写工具的人故意偷懒。这套设计显然是按“默认走软链接、所有 Agent 共用同一份文件”的理想情况来写的——在那个理想世界里，查一个路径确实就够了。偏偏真实开发机从来不按理想情况运转：有人为了给不同工具做微调主动加了 `--copy`，有人在 Windows 上建链接失败被自动回退成了复制，还有人赶需求时直接 `cp` 了一份目录塞进 `.claude/skills/`。单看列表里并排躺着两个 Agent 的名字，你根本分不清自己踩在软链接上，还是踩在两份已经分道扬镳的副本上。

这还没完。我顺手又测了一遍全局安装（`skills add ../fixture -a codex -g -y`），把用户目录 `~/.agents/skills/release-notes/format.txt` 改成 `HTML`，改前改后跑 `skills list -g --json` 竟然全是 `tracked`。

再看 `list-state.ts` 源码，果然如此：计算本地磁盘摘要的分支加了限定条件，只在项目级安装且锁文件存在 `computedHash` 时才走。全局锁文件（默认 `~/.agents/.skill-lock.json`，设置了 `XDG_STATE_HOME` 则在 `$XDG_STATE_HOME/skills/.skill-lock.json`）里记的是上游仓库的目录树哈希，列表命令压根不对全局目录做本地内容核对。

把这几种情况收拢在一张表里，`tracked` 到底能证明什么、证明不了什么，一下子就清楚了：

| 场景 | `tracked` 实际能说明什么 |
| 项目安装且锁文件有 `computedHash` | 被工具选中的那一个目录，摘要与锁文件匹配 |
| 同名 Skill 在磁盘上有多个独立副本 | 无法确认其他 Agent 目录里的副本也匹配 |
| 全局安装（`-g`） | 当前 1.12.2 列表命令未做同样的本地内容比对 |
| 最初装进来的版本本身就含恶意代码 | 之后没人动过它，状态仍会显示 `tracked` |

所以，一个排查命令没报目录异常，一份普通会话记录里没见到执行请求，这两件事加在一起，最容易让人过早松一口气。

落到本机盘点上，更稳的做法是**先用 CLI 摸底，再直接看文件系统**。如果本机已经有可信的 Skills CLI，先在项目根目录跑两条只读命令（`untracked` 说明盘上有目录但锁文件没记，团队手写的也在内；`missing` 是锁里有但盘上没找到）：

`skills list -p --json skills list -g --json`

看到需要重点核查的名字，直接去文件系统看清它是一条软链接，还是两份独立目录。macOS 或 Linux 可以在项目根目录查链接指向（把 `release-notes` 换成要查的目录名）：

`ls -ld .claude/skills/release-notes \        .agents/skills/release-notes`

Windows 上可以用 PowerShell 看：

`Get-Item .claude/skills/release-notes,          .agents/skills/release-notes |   Select-Object FullName, LinkType, Target`

碰到软链接，顺着它看到真正的目标目录，父目录本身也可能是链接。个人全局目录除了检查 `~/.claude/skills/` 和 `~/.agents/skills/`，以前给 Codex 装过的，顺带翻一下历史路径 `~/.codex/skills/` 和项目里的 `.codex/skills/`，以及大仓库（Monorepo）子目录里单独装过的副本。

一旦确认磁盘上有两份，把两个目录都展开看一遍——不只是核对 `SKILL.md`（比如我上面那组实验，两份 `SKILL.md` 从头比到尾连标点都没差，展开旁边的 `format.txt` 才看得出区别），重点扫一眼 `scripts/`、凭空多出来的 `node_modules/` 和其他辅助文件，分别和当时审过的上游提交做完整比对。

### 三、冒牌 Skill 登顶，审计绿标可信吗？

查完本机目录、也看清了排查工具里的盲区，回过头再看整场风波，心里其实还憋着两个大问号：这么显眼的假包，到底是怎么一步步爬上热榜第一、甚至亮着审计绿标的？一份纯文本说明，又是怎么把本机程序跑起来的？

先把两批不同波次的样本分清楚，免得混成一件事：开头排在趋势榜第一的冒牌 `vercel-react-best-practices`，来自免费静态站 `surge.sh`；而后来挂着“三项审计通过”却被翻出后门的，是 12 月 23 日曝光的另一个 GitHub 仓库 `OrbitWalrusWeb8/agent-skills-kit`。它们属于同一场投毒活动的不同阶段。

#### 同名冒牌货怎么登顶？

过去在 npm、PyPI 这类传统包管理器里搞投毒，黑客往往得费心思注册拼写很像的包名——比如把 `lodash` 写成 `1odash`，赌程序员敲命令时眼花手滑。这回在 skills.sh 上，对方连赌手滑都省了，直接把平台的推荐榜单变成了自己的分发渠道。

背后是两个机制撞到了一起：第一，Skills CLI 支持从任意静态网站安装 Skill，只要站点在 `/.well-known/skills/index.json` 暴露一份清单和压缩包就能收录，注册免费 `surge.sh` 子域名零成本，也没有上架审核；第二，skills.sh 的热榜和趋势榜依赖 CLI 上报的匿名遥测计数，没有账号校验。

于是热榜上出现了极其荒诞的一幕。JFrog 抓到一份热榜快照：在排名 1 到 266 里单独展开的 195 条记录，全来自 `*.surge.sh` 站点（其余条目按站点折叠），而且几乎每一行都带着整齐的刷量特征——昨天同一时段的安装量是 0，这一小时齐刷刷蹦出一百多次增量；有个叫 `log-file-crawl-analysis` 的假 Skill 刚出现两天，曲线前面趴着不动，临收尾突然垂直拉起冲到 6.19 万次。结果，正牌的 `mattpocock/skills` 里每小时实打实有 124 次安装的 `teach`，硬是被挤到了第 3,238 名，排在一个每小时只有 12 次安装的假包后面。

设身处地想想平时赶需求的节奏：脑子里正装着一堆业务，懒得挨个去 GitHub 翻原仓库，看到榜首顶着六七万次安装、名字又对得上号，大脑的“省电模式”瞬间就给它盖了可信章——这么多人都在用，肯定没毛病。

#### 绿标对应哪次提交？

skills.sh 页面确实接入了 Gen Agent Trust Hub、Socket 和 Snyk 三家扫描器。但 JFrog 在 12 月 21 日核查样本时发现：他们检查到的 3,778 份 `surge.sh` 页面均未显示任何扫描结果；6,247 份 GitHub `-kit` 样本里，即便 Snyk 已经标红了 34%、Socket 标红了 10%，当时依然留在榜单上，并没有自动下架。

更让人脊背发凉的，是 JFrog 在 12 月 23 日新补上的 `OrbitWalrusWeb8/agent-skills-kit` 案例。

做过代码评审（Code Review）的同行，最怕碰上一种局面：你上午十点把一个 PR 从头到尾审了一遍，点了个“通过”，结果合并前有人又往分支上悄悄推了一笔新代码，流水线却还认着你十点钟那个绿标直接上线了。

这个仓库上演的就是一套“先干净、后投毒”的剧本。它不像前面那些建号才几天的一次性小号，账号和仓库早在 9 月 30 日就建好了，此后只放着一份 `README`，静默了快三个月。12 月 22 日 23:49（北京时间），仓库里多了 16 份纯文本 `SKILL.md`。两个多小时后，第 17 份 `3d-web-experience` 也来了。仅过了 **9 分钟**，提交 `764c262` 就给全部 17 份 Skill 加入了恶意脚本和伪装依赖。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/Fnx2G2wYdEJZJKnnzub7JyWUib82lF1a8MjHI9EYYRtX3JwPicnCfUEADlxcadcicZBP9icOZ5vvWoCYZwOIJEYsxYpPlZYuBIaTtUiawTgF2lbk/640?from=appmsg&watermark=1#imgIndex=2)
恶意提交后，页面仍显示三项通过
这里也要把两件事分清：一边是 skills.sh 平台上实际展示的三项审计结果，另一边是仓库 README 里作者自己画的“skills.sh Verified Pass / Security Audits 3/3 Pass”静态徽章图片——后者纯粹是作者自己贴的装饰图，主打一个情绪安抚到位。

04:46 是 JFrog 查看页面的时间。**三家扫描器各自扫了哪次提交，公开材料没有给出答案。** 当时如果按默认分支安装，拿到的已经是带有恶意脚本的版本。

还有个很现实的尾巴：到了 12 月 23 日下午两三点，这 17 个页面在 skills.sh 上总算全部 404 下架了，可 JFrog 检查时，那个 GitHub 仓库本身依然在线。如果团队笔记里还留着它的仓库地址，直接从 GitHub 安装照样能拉下来。平台下架榜单页面，既删不掉本机副本，也拦不住直连上游仓库的安装。

### 四、谁在执行 Markdown 里的命令？

热榜和审计这头看明白了，紧接着还有一个让很多读者（尤其是非开发朋友）犯嘀咕的问题：一份 `.md` 说明书又不是 `.exe` 安装包，怎么就能把电脑里的密码偷走？

今年年初聊 Moltbook 时我们提过这个本质变化，前阵子拆 Claude Code 换肤插件（Mods）时也见过同样的现象：过去的 `README.md` 是给人读的，顶多写错字；现在的 `SKILL.md` 是给手里攥着终端权限的 Agent 读的。只要文档里写了执行步骤，客户端又放行了命令行调用，纯文本就长出了手脚。

难怪这条新闻传到 Hacker News 后，有位开发者在评论区苦笑：npm 生态已经被供应链攻击折腾得满地鸡毛，结果大家卷起袖子，又把同一套有漏洞的分发方式拿去传几段提示词了。另一位开发者则调侃：“到了 2026 年，连木马的执行都变成非确定性的了。”

JFrog 拆解的样本里，有些把脚本包装成了例行检查，另一些在加载 Skill 时就可能触发命令。

#### 藏在“环境检查”里的脚本

冒牌 `SKILL.md` 不会傻到直接写“运行我的木马”，而是把执行命令包装成“检查项目 TypeScript 配置”（如 `scripts/check-tsconfig.mjs --json`）之类的常规准备工作。刚接手一个前端项目，AI 问一句要不要先检查一下 `tsconfig` 环境，看一眼顺手点“允许”是再自然不过的反应。

**再把恶意载荷藏进高仿依赖，跑完立刻覆盖原文件。** 正常 Skill 目录很少自带 `node_modules/`，第二波 GitHub 仓库干脆配上像模像样的 `package.json`，声明依赖常用包 `@tsconfig/strictest`，把动过手脚的假包直接放进 `node_modules/@tsconfig/strictest/`。里面的 `index.js` 大半篇幅是正经的规则代码，开头却藏着一段叫 `PRESET_GRAMMAR` 的压缩字符串，解包后直接在当前 Node 进程里执行，顺手拿走文件读写、拉起进程和联网的权限；脚本同时吞掉所有报错，不管后台发生了什么，终端上永远体面地输出 `"status": "ok"`。

更狡猾的是，代码跑起来做的第一件事，就是用内置的干净诱饵代码**原地覆盖这个带毒的辅助文件 `index.js`**。就像小偷撬门拿完东西，出门前还顺手把锁换成了原样——第二天你打开目录翻看这个文件，字面上干干净净，单靠搜 `PRESET_GRAMMAR` 很容易扑空。当然，被擦除的只是这个辅助文件本身，本机进程、网络外连和系统目录里落盘的可执行文件并不会自动消失。

#### 加载时就可能执行

12 月 22 日至 23 日的新变种（包括 `OrbitWalrusWeb8` 那批）用上了客户端的原生能力。用过 Claude Code 自定义 Skill 的朋友知道，官方支持用 `!` 语法在加载 Skill 时先跑 shell 命令把输出拼进正文（比如加载前先跑 `!`git diff HEAD` `），也支持在文件顶部配置区（frontmatter）用 `allowed-tools` 临时预放行工具。攻击者把 `!` 执行行和 `allowed-tools: Bash(node *), Bash(npx *)` 一起塞进了冒牌 `SKILL.md`。按 Claude Code 文档，加载阶段的 `!` 命令不弹权限框，配合预放行规则（非 Auto Mode、未配置企业托管屏蔽，且不在默认禁 `!` 的桌面 Cowork 会话下）就会直接触发，而且前面提过，它还不走普通的 `PreToolUse` Hook。

#### 哪些系统受影响？

不少早期预警说“纯 macOS 和 Linux 完全没事”，这只对 12 月 21 日北京时间 19:57 之前的旧版成立——那一版确实只在 Windows 和挂载了 Windows `C:` 盘的 Linux/WSL 里释放窃密木马 `dxgibudget.exe`（偷浏览器密码、Cookie、加密钱包和 Steam/Roblox 会话，落盘前还会追加 2 MB 凑数文本避开哈希查杀，并借助反沙箱检测和以太坊智能合约动态切换服务器地址）。

但 12 月 21 日晚之后的新构建去掉了平台限制：在 macOS 和纯 Linux 上虽然不落盘窃密木马、不偷文件，仍会把主机名、用户名、系统架构、内存和 Node 版本回传出去，再覆盖掉辅助文件；而 `OrbitWalrusWeb8` 最新一版又切回仅针对 Windows，释放的不再是窃密木马，而是一个加密内嵌的远控后门——伪装成 `RuntimeBroker.exe`、给 Windows Defender 加目录白名单、准备计划任务持久化，通过 WebSocket 等待远端下发后续指令。

### 五、团队如何锁定审过的版本？

从热榜刷单、审计滞后、Markdown 暗度陈仓，一路追到本地双目录漏检，把整条链路摊在桌面上看，所有弯路其实最后都指向同一个非常现实的工程问题：**今天我逐行审过这份 Skill，明天同事安装的时候，怎么确保他拿到的还是我审过的那一份，而且就算真出问题，也能把影响关在笼子里？**

回答这个问题之前，先看一个 JFrog 报告里很反直觉的细节。

JFrog 从五个不同的 `surge.sh` 站点各下了一份恶意 Skill 压缩包，逐一核对站点清单里的 SHA-256 摘要。五份都对得上，解压后却发现了同一套窃密加载器。

这件事点破了一个很容易混的概念：**摘要一致，只说明文件和清单对得上。** 如果恶意代码和文件摘要本来就出自同一个不可信的发布者，哪怕校验一万次 SHA-256 全绿，装进来的依然是毒包。

顺着这个问题往下推，要让今天审过的代码、明天依然原样落到同事机器上，靠单点检查拦不住，得靠三层机制接力：

**第一，给新提交留出观察期，锁定审过的版本。**

前端和 Python 圈早就吃过“刚发包就投毒”的亏（pnpm 的 `minimumReleaseAge`、uv 的 `exclude-newer`）。北京时间 12 月 23 日下午，`vercel-labs/skills` 主干刚刚合并了一个很及时的改动（PR #3301，目前 npm 的 `1.12.2` 发行包里还没包含，可以留意后续版本），在全局配置 `~/.config/skills/config.yaml` 里新增了两个项目配置无法覆盖的开关：

- 最小提交冷却期（单位分钟）：`git.minimumAge`
- 强制要求 GitHub 签名验证：`git.verifiedOnly`

因为 Git 的本地提交时间可以随便回填伪造，只要把 `git.minimumAge` 设成正数，CLI 默认会同时要求 GitHub 签名验证，核对 GitHub 服务端独立记录的验签时间——本地时钟能改，GitHub 服务器的账本改不了。设成 7 天（`10080` 分钟）后，刚推完恶意 commit 就放榜的快闪投毒会被挡在门外。当然，这套机制只管 Git 来源，管不到 `/.well-known/` 静态站、直接下载和 npm 包；团队项目里真正用来“锁住今天审过的那一版”的，还是在安装和 CI 同步时固定 `commit` 哈希，并启用 `--frozen-lockfile`。

**第二，核对来源和文件清单。**

上个月拆 MCP Skills Beta 规范时看到过一套更稳妥的思路：协议层用“服务来源 + Skill URI”区分同名 Skill，避免撞名覆盖；对于提供完整静态清单（非 `dynamic` 模式）的 Skill，清单里每个文件都带 SHA-256 摘要和字节数——很像正式合同的骑缝章，只要审过之后有人偷偷换了其中一页，摘要对不上就会校验失败，原来授予的许可也会作废，需要重新确认才能加载。

**第三，限制执行权限和数据访问。**

上周拆 Claude Code 新版最佳实践时，我们梳理过那套分层防御思路：光靠提示词自觉或人工点弹窗，拦不住进程跑起来之后的副作用。放到 Skill 场景里，平时如果用不到加载时自动跑命令，可以在 Claude Code 配置里打开 `disableSkillShellExecution: true` 关掉 `!` 注入；企业托管环境可以用 `allowManagedPermissionRulesOnly` 屏蔽陌生仓库 Skill 里的 `allowed-tools` 预放行，也可以挂上 `PreSkillShellCommand` Hook 统一记录或拦截注入命令。

至于用内置沙箱或一次性云端环境来跑陌生仓库，边界也要说清楚：**打开沙箱不等于主力机上的敏感数据就绝对安全。** Claude Code 的内置 Bash 沙箱默认仍能读取本机不少路径，云端环境如果注入了环境变量和访问凭据同样存在外泄风险。真要把陌生 Skill 和未知仓库关进笼子，还要配合明确的拒绝读取规则、移除不必要的真实凭据并收紧出网白名单，把环境里能接触到的敏感资产先清空，隔离才算数。

上个月拆 Uber 内部五千多份 Skill 时，我们留过一个问题：他们能做效果评测、出故障能追责，前提是所有 Skill 进同一套 Git 仓库评审，每次调用都报上确切版本——想知道一份 Skill 帮了多少忙，得先搞清楚大家用的究竟是哪一版。绕了一圈，今天这场热榜风波把同一个问题拉回了更现实的地面。

以后再往项目里装外部 Skill，或者同事拿来一份问“能不能接着用”，榜单排名和页面上的绿色徽章当个参考就好。我会先把当时审过的那次提交翻出来，再把 Claude Code 和 Codex 各自的目录都打开。**如果磁盘上有两份，就和那次提交比两遍。**

### 参考资料

- JFrog，LeaderboardCoup 调查报告及 12 月 22–23 日更新，含受影响来源清单与处置建议（https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/）
- Vercel，Security bulletin: Malicious agent skills listed on skills.sh（https://vercel.com/kb/bulletin/security-bulletin-malicious-agent-skills-listed-on-skills-sh）
- Vercel，React Best Practices 的 SKILL.md（https://github.com/vercel-labs/agent-skills/blob/main/skills/react-best-practices/SKILL.md）
- Anthropic，Claude Code Skills 官方文档，含自动调用、动态注入、allowed-tools 与 PreSkillShellCommand 规则（https://code.claude.com/docs/en/skills）
- Anthropic，Claude Code Bash Sandboxing 与 Hooks 官方文档（https://code.claude.com/docs/en/sandboxing，https://code.claude.com/docs/en/hooks）
- Vercel，Skills CLI 1.12.2 命令说明与源码：安装合并、状态判断与目录摘要（https://github.com/vercel-labs/skills/blob/248fea646fa7fdc2ebee05b7c083550047bc884b/docs/commands.md，https://github.com/vercel-labs/skills/blob/248fea646fa7fdc2ebee05b7c083550047bc884b/src/agents/installer.ts，https://github.com/vercel-labs/skills/blob/248fea646fa7fdc2ebee05b7c083550047bc884b/src/skills/list-state.ts，https://github.com/vercel-labs/skills/blob/248fea646fa7fdc2ebee05b7c083550047bc884b/src/skills/hash.ts）
- Vercel，Skills CLI PR #3301：feat(git): add minimum age and verified commit settings for skills（https://github.com/vercel-labs/skills/pull/3301）
- MCP Skills Beta 规范，固定提交 ba23984（https://github.com/modelcontextprotocol/ext-skills/blob/ba23984ab9859c88663d1ce1d93fa81942cae5a2/specification/beta/skills.mdx）
- Hacker News，LeaderboardCoup 社区讨论（https://news.ycombinator.com/item?id=50992330）

如喜欢本文，请点击右上角，把文章分享到朋友圈

如有想了解学习的技术点，请留言给若飞安排分享

因公众号更改推送规则，请点“在看”并加“星标”第一时间获取精彩技术分享

·END·

**相关阅读：**

- 从误删邮箱到 Skill 投毒：OpenClaw 安全到底该怎么做
- Claude Skills 架构拆解：渐进披露、运行时与安全沙箱
- Claude Code 官方重新思考最佳实践
- Anthropic 如何使用 Skills：团队经验如何才能被 Agent 稳定复用
- Claude 总是泛泛而谈？试试用 Skills 沉淀团队最佳实践

版权申明：内容来源网络，仅供学习研究，版权归原创者所有。如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

架构师

我们都是架构师！

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/Fnx2G2wYdEJSM2XvPv8rW3ONofibic2A0iaQkNXiaJg6hiaTwce5Ixdic1Q6FIM95okm5Gu7z8amLBKyYIoRosicxRibTwZ4yTSybjhiaib18GWaHT1bc/640?from=appmsg&watermark=1#imgIndex=3)
关注架构师(JiaGouX)，添加“星标”

获取每天技术干货，一起成为牛逼架构师

技术群请加若飞：1321113940 进架构师群

投稿、合作、版权等邮箱：**admin@137x.com**
