---
schema_version: 1
article_uid: beautyarch:2026-12-24:4f3cbe90
account: beautyarch
title: 腾讯微信团队提出 Skills 进化架构，让 Agent Skills 越用越强
source_url: https://mp.weixin.qq.com/s/1HB3Gc3c0s0p_l9XIohwlg
published_at: '2026-12-24T08:00:00+08:00'
collected_at: '2026-12-25T10:30:00+08:00'
archived_at: '2026-12-25T10:16:09+08:00'
author: 玄姐
digest: SkillHone 是腾讯微信团队开源的一套 Agent Skill 持续进化框架，论文已被 EMNLP 2026 Industry Track 接收。
content_hash: sha256:073ae3c207f7f9db3d70c51c3399931db391a8c086a09cc8deaa0194b03c7d4e
short_hash: 4f3cbe90
repost_of: null
---

大家好，我是玄姐。

SkillHone 是腾讯微信团队开源的一套 Agent Skill 持续进化框架，论文已被 EMNLP 2026 Industry Track 接收。

![图片](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSnZbJNrlCMnqV7HfWdQhnAMYmJCQ4ytyx9dVIsyxYTa5KXM7QshJmvPDzNmx7gr4BQ9xZE8RYjiabkIOa1uWgJuIell4Qz0y7kk/640?wx_fmt=png&from=appmsg)

它盯上的是一个很实际的问题：很多 Skill 在评测集上优化过几轮，分数确实涨了，但放到真实环境里跑上几个月，接口变了、脚本失效了、外部页面结构改了，后续接手的 Agent 又开始重复踩坑。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSmNHRdiaeWRJqbFZHJufd6jGyR03ZdajU96jHnvJJkD9bUqyr8rrhZsHibPMdmgWXENpib4CvYoN3IicXfiaSgvmfLp1VSy5ttWbpbc/640?wx_fmt=png&from=appmsg)

问题出在大多数 Skill 优化方法只交付一个新版本，没有交付这个版本是怎么改出来的。SkillHone 的核心思路，是把 Skill 当成一个需要长期维护的软件仓库，除了保存最新代码和文档，还把每次修改背后的诊断、候选方案、评估证据和最终决策一起留下来。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSlXrTf3zRb4gga5OFrlUfjKxb0Kc9nuGxWVjWg4crlc29lpL4jicy1NHkb9aasCMkFJ20cLCxKoU959zpGicdj7TFlf9T8aQhE7I/640?wx_fmt=png&from=appmsg)

PS：AI 更多案例深入免费学习去这里，扫码直达官网：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSmRdiaCtliaqZ29KkvdxIkriaLV0q0JwsQVCjPAgqbHCPVic9KtrOVO5XWH1oevoLOqzujCJu3gy4XuHUfvavChhk04w8XkIGiamUEQ/640?wx_fmt=png&from=appmsg&watermark=1&wxfrom=5&wx_lazy=1&tp=webp#imgIndex=1)

-
-
-

```
`1.打开 AITutor 新一代 AI 原生学习伙伴：www.aiaitutor.com ``2.在首页输入"你想学习的AI知识” 就能看到更详细更丰富案例。``3.包含了图文、视频、播客、闪卡、代码、测验等9种学习模态。`
```

# 一、Skill 会迭代，不代表 Skill 会积累

在 Claude Code、Codex、Hermes 这类运行时里，一个 Skill 通常不只是一个 SKILL.md 文件。它是一组可以按需加载的资产，里面包含任务说明、操作流程、脚本、参考资料、模板和输出规范。

文件可以复用，但维护是另一回事。

论文把现有的 Skill 改进方式归纳成两条路线。

第一条是生成式构建，以 Skill-Creator 为代表。输入任务描述、示例和参考文档，生成一个可加载的 Skill 包，交给后续会话使用。这条路径胜在快，但产物交付之后，构建过程中试过什么、排错过什么，大多没有结构化地留下来。

第二条是反思式优化，以 GEPA 和 Hermes-SE 为代表。系统围绕 Skill、提示词、工具描述或代码做「变异、评估、选择」，跑完一轮有边界的优化，留下分数更高的那个版本。

这两条路都有一个共同点：以工件为中心。

一份新的 Skill 工件只告诉下一个 Agent「现在长什么样」，却不告诉它：

-

上次失败到底是哪类原因引起的？

-

哪些备选方案已经试过，为什么被否决？

-

某个补丁当时为什么有效，换个环境后为什么又失效了？

-

评估报告里的结论，对应的是哪个具体失败模式？

论文用一个很典型的例子说明后果。搜索接口触发限流，第 t 版 Skill 加上 fallback()，切换其他 API，问题缓解；到第 t+1 版，系统又改成 cached()，使用缓存数据；再到第 t+2 版，新的 Agent 不知道历史取舍，可能又把早已不适合当前故障模式的旧修复搬回来。

文件 Diff 只能解释「哪几行变了」，解释不了「当时为什么这样改」。长期维护缺的正是这层上下文。

# 二、整体架构：两个仓库、两侧权限、一个调度器

SkillHone 的设计可以把它的目标说清楚：模型后端和外部工具保持固定，系统持续修改的是 Skill 包本身。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSnE5gjfmRglqomibDHcibGnXFlymASkqMSKj5uI6uPJqNyvkEdcwrFKicfQEuP4BE3ibCjBwIylvCYdt12nK8QvCicnoNIGnL737NicI/640?wx_fmt=png&from=appmsg)

在论文架构里，SkillHone 形式化为一个三元组：优化团队、评估团队和运行时调度器。真正稳定的结构不是某几个固定的 Agent 角色，而是两侧之间的权限边界。

它维护两个相互关联的仓库：

-

Skill 仓库：存放当前版本的 Skill 包，包括 SKILL.md、脚本、参考资料和模板。

-

Skill 评估仓库：存放练习探针、标准答案、验证器、回归集、执行轨迹和评估报告。

围绕这两个仓库，优化侧和评估侧各有一条硬边界。

![图片](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSnlmicNpHTicPY1RUSjcibcpn4hnKNl4ogUe9pcwutvmGvVJjNib2RJuo1m0n5iaKqZoeBrbtKf3PRrJYfwibLBdicF7ic4xjabX5DPgia0/640?wx_fmt=png&from=appmsg)

为什么要卡得这么严？

如果负责改 Skill 的 Agent 能直接看到标准答案和验证器，它很容易把「提升能力」做成「迎合测试」。把答案背进提示词，分数也能涨，但换个问题就露馅。

所以评估侧跑完测试后，只把脱敏报告交给优化侧。报告里保留失败模式归纳、聚合结果和诊断假设，隐藏未脱敏的目标答案、验证器和完整轨迹。最终基准评测则放在优化循环之外。

调度器的位置也很克制。它只做三件事：按需创建子智能体、在两侧之间路由证据和请求、记录已接受的结果。它不直接改 Skill 仓库，也不接触未脱敏的评估资产，更不替任何一侧拍板。

论文列出的 Proposer、Explorer、Developer、Reviewer、Decider，以及评估侧的 Executor、Diagnoser、Reporter、Auditor，并不是一批常驻在线、身份固定的 Agent。它们只是反复出现的派发模式。每次任务来了，运行时按需拉起新的子智能体，分到哪个团队，就继承哪个团队的权限。

这意味着 SkillHone 并不要求绑定某一种专用运行时。只要底层的 Agent 框架支持带权限约束的子任务派发，就可以承载这套机制。

# 三、持久化决策历史：一轮优化，留下两份产物

SkillHone 把第 t 轮开发记录写成四元组：

-

```
`h_t = (q_t, r_t, e_t, o_t)`
```

四个元素分别对应：

-

q_t：诊断，当前失败可能是什么原因。

-

r_t：候选修订，准备具体改哪些内容。

-

e_t：评估证据，改完之后观察到了什么，以脱敏形式提供。

-

o_t：结果，只能是接受、继续修改、拒绝或暂缓四种之一。

到第 t 轮为止，所有历史记录累积成决策历史 H_t。后续优化子智能体面对新报告时，会先检索 H_t 里的相关记录，再决定是重新检查旧诊断、在新证据下重试旧方案，还是绕开一条已经被证伪的路。

这里有一个容易被忽略的细节：被拒绝的修改同样会留下记录。

如果一轮修改没有通过评估，当前 Skill 版本回退或保持不变，但「为什么失败」依然进入历史。下一轮 Agent 拿到的就不只是失败后的残局，还有这次试错排除了什么。

所以 SkillHone 每一轮优化实际有两份产物：一份是当前 Skill，另一份是维护这个 Skill 所需的历史。前者进入下一轮执行，后者决定下一轮从什么认知起点继续改。

历史也不是不可推翻的教条。环境变了，过去被拒绝的方案可能重新值得尝试；过去好用的补丁，也可能已经过时。它的作用是避免无意识地重复推导和重复踩坑，而不是把旧结论锁死。

# 四、用 Git 工作流承载进化，收益来自「局部回滚」

论文里，持久化决策历史是通过一套 GitHub 风格的仓库操作落地的：

-

Issue 记录诊断出的失败模式。

-

Pull Request 承载具体的 Skill 修订。

-

Merge 或 Reject 记录最终结果。

-

Wiki 汇总跨轮次的失败经验与上下文。

这也是 SkillHone 和普通提示词优化最不一样的地方：它优化的是整个 Skill 包，而不是只改 SKILL.md 正文。一个 PR 里可以同时改说明文档、搜索脚本、页面解析脚本和 Wikidata 查询脚本。

论文附录给了一条很具体的五轮优化轨迹。所有对比方法从同一个种子 Skill 出发，初始探针准确率是 30%。

-

第 1 轮（PR #2）：针对 DuckDuckGo 搜索失败、错误处理和时间管理问题，同时修改 SKILL.md 和 6 个脚本文件，探针准确率从 30% 升到 60%。

-

第 2 轮（PR #4）：加入真实网页搜索修复和 write-early 策略，但执行预算卡得过严，准确率掉回 50%。

-

第 3 轮（PR #12）：没有推翻前两轮的全部工作，而是合并有效部分、放宽过度严格的预算并减轻验证负担，准确率升到 65%。

-

第 4 轮（PR #16）：收紧预算，同时新增名称格式规则和 Wikidata SPARQL 脚本，准确率又降到 60%。

-

第 5 轮（PR #21）：只把预算回退到 20，保留这一轮刚加的名称规则和 SPARQL 脚本，准确率最终到 70%。

同一组练习探针上，Hermes-SE 在第 1 轮从 30% 升到 50% 后，后续几个候选变体因为标量分数不过关被整体跳过，最终一轮才回到 40%。

这组对比把「决策历史」的价值讲透了。只看一个总分信号，候选方案退步了，最常见的处理是整包接受或整包丢弃。有了按文件、按改动意图记录的决策上下文，下一轮就能做局部回滚：把拖后腿的预算规则撤掉，把有效的名称规则和 SPARQL 脚本留下。

它优化的不是一次性的分数峰值，而是让每一次回滚都有精度。

# 五、开源仓库现在的样子：和论文原型不完全是一回事

如果只看论文，很容易以为 SkillHone 的日常形态就是「双侧多智能体加双仓库跑 Benchmark」。翻官方仓库的 README 和文档会发现，当前开源实现把日常使用路径大大缩短了。

官方仓库明确把优化分成两种模式：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSlErDzibMKaVgkibic6rfQnJsibj40K1SK0LFNd8icWDQ0ic3ft0rDUr3dRdWhhnh8dI6PqcuSbn3MXUTEZfnkEYJKMeMbZZQrehtpW0/640?wx_fmt=png&from=appmsg)

 日常维护不需要先搭一套 Benchmark。Agent 遇到故障就记 Issue，在隔离分支上修复并挂回归测试，宿主校验提交和测试结果后创建本地 PR，最后由人审阅合并。

这里的本地仓库，是真的本地 Git 工作流。每个导入的 Skill 都会变成一个独立的 Git 仓库，不需要外部数据库、Git 服务器、Token 或 Webhook。审计记录和门槛数据存在本地 SQLite，官方还提供了一个本地 Web 工作台，把 Skills 状态、待审批 PR、运行记录、Issue 和 Wiki 放在同一个界面里。

修复执行器也有两个选择：

-

默认的 auto 或 native 路径直接交给当前 Agent，沿用当前会话的模型、账号和供应商，不要求额外配置 DeepSeek Harness。

-

dsh 路径使用可选的 DeepSeek Harness 托管执行器，适合希望由托管后端跑修复的场景。

合并策略默认是 review，测试通过后 PR 也会留在审批箱里等人确认。只有主动开启 automatic，测试门禁通过的 PR 才会自动在本地合并。无论哪种策略，push 到远端都需要用户单独授权。

还有一点值得肯定：官方文档没有把隔离边界吹过头。论文强调优化与评估的结构分离，而开源文档坦率说明，当前实现主要通过临时 Git 副本、移除 remote、隐藏 Eval 路径和脱敏报告来降低泄露风险，并不等同于容器或虚拟机级别的敌对进程隔离。本地 native 会话也属于受信宿主会话，不能宣称具备隐藏答案的硬隔离，相关隐藏评测参数会被明确拒绝。

做企业级落地时，这个区别很重要：提示词约束加仓库路径隔离，适合普通工程维护和能力优化；如果评估答案涉及高价值商业秘密或对抗性测试，还需要在操作系统或容器权限层再做真正的隔离。

# 六、实验效果：分数、消融、迁移和成本一次看全

## 1. 公开基准：没有商业搜索栈，平均分反超商业 Deep Research 基线

论文主实验选了深度调研场景，覆盖两个基准：

-

GAIA 的纯文本验证子集，考多步信息查找和事实依据。

-

WebWalkerQA 的英文部分，考网页导航和信息提取。

优化数据只有从 WebShaper 采样的 20 个样本，和最终评测集完全不重叠。负责读反馈、做诊断和改 Skill 的控制模型是 Claude Opus 4.6；真正执行 Skill 并产出最终分数的骨干模型是 Qwen3.6-35B-A3B。

开放网络组没有预集成搜索工具，只能靠通用 Agent 运行时、公开网页访问和 Skill 包里的搜索、解析、提取与恢复流程去完成任务。商业参照组则使用商业检索服务。所有开放网络方法共享从 ClawHub 和 SkillHub 选出的同一批社区 Skill 池。

系统

GAIA 平均准确率

WebWalkerQA-EN 平均准确率

商业检索 deep-research agent

48.8%

63.2%

Existing-Skills（直接加载现成 Skill）

41.7%

50.2%

Skill-Creator

44.1%

38.1%

Hermes-SE

50.4%

53.0%

SkillHone

64.6%

66.4%

SkillHone 在 GAIA 上比商业检索参照高 15.8 个百分点，在 WebWalkerQA-EN 上高 3.2 个百分点。相比反思式优化基线 Hermes-SE，分别领先 14.2 和 13.4 个百分点。

分数分布也能看出问题出在哪里。GAIA 的 L2 档，SkillHone 是 66.7%，Hermes-SE 是 40.9%，商业参照是 47.0%；主要增益集中在需要多跳检索、交叉核验和失败恢复的任务上。

但平均分领先不等于所有档位都赢。GAIA L3 档，SkillHone 和 Hermes-SE 同为 31.6%；WebWalkerQA-EN 的 Easy 档，SkillHone 是 53.7%，商业检索参照是 58.5%。这个结果不能扩大解释成「全面超过所有商业 Deep Research 产品」。

另一个直观结论是，把一堆相关 Skill 塞给 Agent，效果只有 41.7% 和 50.2%，甚至不如某些优化基线。真正拉开差距的是把组件组织成什么时候泛搜、什么时候追源、什么时候核验、走不通时怎么恢复的完整流程。

## 2. 消融实验：决策历史的贡献大于角色隔离

最新版论文补上了两个核心机制的消融，直接回答了「到底是多 Agent 分工有用，还是决策历史有用」。

配置

GAIA

WebWalkerQA-EN

完整 SkillHone

64.6%

66.4%

去掉决策历史，保留角色分离

51.2%

55.5%

保留决策历史，去掉角色分离

58.2%

61.1%

去掉决策历史，两个基准分别掉了 13.4 和 10.9 个百分点；去掉角色分离，分别掉 6.4 和 5.3 个百分点。

角色分离主要防的是评估数据泄露和过拟合，决策历史才是跨轮次少做无用功的关键变量。

## 3. 跨模型迁移：换骨干模型，不用重新优化

实验还做了一次交叉验证。把在 Qwen3.6-35B-A3B 上进化出来的 Skill 包，原封不动拿到 Claude Sonnet 4.6 上直接运行，不做任何针对新模型的再优化。

在 GAIA 上，SkillHone 的 Skill 包拿到 72.4%，Hermes-SE 是 62.2%，Existing-Skills 是 56.7%，Skill-Creator 是 48.0%。SkillHone 分别领先 10.2、15.7 和 24.4 个百分点。

这说明进化出来的东西不只是对某一个模型脾气 memorization 式的适配，而是一条能被不同执行模型读懂并遵循的任务流程。当然，这里比较的是同一迁移模型下不同 Skill 包的表现，论文没有给出 Claude Sonnet 4.6 搭配商业搜索栈的对照组。

## 4. 内部工具分析场景：7 个场景平均提升 18.8 个百分点

论文 v4 还披露了微信内部的工具调用分析场景。每个场景使用固定的精确匹配评测集，测试请求经过脱敏，参考答案由 LLM 标注后经人工核验。

优化后的 Skill 相对初始种子 Skill 的准确率变化如下：

场景

准确率提升（百分点）

Counting（计数）

+30.0

Aggregation（聚合）

+26.3

Structure parsing（结构解析）

+25.0

Density estimation（密度估计）

+23.1

Span retrieval（片段检索）

+21.5

Filtered ranking（过滤排序）

+5.9

List filtering（列表过滤）

+0.0

平均

+18.8

7 个场景里有 6 个提升，列表过滤场景基本持平。提升最明显的恰恰是初始流程里可复用分析步骤写得不够细的任务，这也很符合 Skill 作为「操作手册」的定位。

## 5. 成本效率：总开销略高，单位收益成本更低

SkillHone 并不是靠省钱取胜的，它赢在收益效率。论文给出的成本对照如下：

指标

Hermes-SE

SkillHone

相对 Skill-Creator 的平均增益

+10.6 个百分点

+24.4 个百分点

开发总成本

25.22 美元

28.89 美元

模型调用次数

690 次

627 次

输入 Token

1.48M

39.9M

输出 Token

0.78M

0.21M

每美元带来的平均增益

0.420 个百分点

0.845 个百分点

每提升 1 个百分点的成本

2.38 美元

1.18 美元

数据背后的结构很清晰：SkillHone 的调用次数更少，输出 Token 也省了一半以上，但为了检索和携带决策历史，输入 Token 涨到了 Hermes-SE 的二十多倍。

结果是总开发费用从 25.22 美元变成 28.89 美元，只贵了一点，换来的平均增益却翻倍以上，每单位增益的成本降到大约一半。对于高频迭代的长期 Skill 来说，这个账比单纯省 Token 更划算。

# 七、上手跑一下：本地安装与导入

当前官方 CLI 需要 Node.js 22.19 及以上版本和 Git。包没有发布到 npm Registry，而是通过 Git 地址安装：

-
-
-

```
`npm install -g --install-links=true ``git+https://github.com/Tencent/SkillHone.git#main``skillhone setup --agent claude-code`
```

setup 的 --agent 参数支持 codex、claude-code、cursor、pi、zcode，也可以用 all 一次接入全部五种运行时。

把已有 Skill 导入成独立管理的 Git 仓库时，官方文档建议第一次先用保守配置：

-
-

```
`skillhone init --from claude-code --mode copy --merge review``skillhone web --open`
```

这里 copy 表示先复制一份托管，不动运行时里的原文件，合并后再用 skillhone sync apply 同步回去；takeover 则会备份原文件并直接把运行时链接到托管目录，合并后立刻生效。想看清每一步改动，先用 copy 加 review 最稳妥。

# 八、结语：Skill 的护城河，正在从「写得巧」变成「改得明白」

SkillHone 最值得借鉴的，不是那张图上画了多少种 Agent 角色，而是它把三件事绑在了一起：权限边界、测试门禁、可追溯的变更历史。

过去我们谈 Agent Skill，重点往往是怎么把一份提示词和脚本写得足够聪明，让它一次跑通。SkillHone 提醒了一件更朴素的事：只要外部环境还会变，Skill 就永远有下一版。

真正让 Skill 越用越强的，不只是下一版比上一版分数高，而是再换一个新 Agent、再隔三个月回来维护时，它依然知道前人改过哪里、为什么改、哪条路已经走不通。版本快照保存的是结果，决策历史保存的才是进化能力。

目前 SkillHone 仍有明确边界：论文只验证了单个 Skill 的独立进化，多个 Skill 相互依赖、共享资源和失败模式重叠时的联合进化还没有解决；公开基准也集中在英文深度调研任务。但从「保存最优工件」转向「保存持续维护能力」，这个方向已经很清晰了。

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
`项目与论文地址``GitHub 仓库：``https://github.com/Tencent/SkillHone``
``论文地址：``https://arxiv.org/abs/2606.08671``
``项目主页：``https://zwlijay.github.io/SkillHone-Project/``
``ACL 正式论文页：``https://aclanthology.org/2026.emnlp-industry.105/`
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

九、加我微信

扫码加我👇有很多不方便公开发公众号的我会直接分享在朋友圈，欢迎你扫码加我个人微信来看👇

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/9TPn66HT932CA5vRKoEicwdIRpxfia2HPNKQIQ2zDewhkTg0AvajwLYcvlsJC3Dsa28Gjq3wIVpPichA8loOTfPRw/640?wx_fmt=other&from=appmsg&wxfrom=5&wx_lazy=1&wx_co=1&tp=webp)

加星标★，不错过每一次更新！

⬇戳”阅读原文“，立即体验 AITutor
