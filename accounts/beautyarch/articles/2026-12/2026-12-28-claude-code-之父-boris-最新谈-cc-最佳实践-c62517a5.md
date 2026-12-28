---
schema_version: 1
article_uid: beautyarch:2026-12-28:c62517a5
account: beautyarch
title: Claude Code 之父 Boris 最新谈 CC 最佳实践
source_url: https://mp.weixin.qq.com/s/CuvgtQ2Stx5ZJwWiwa-PmQ
published_at: '2026-12-28T08:00:00+08:00'
collected_at: '2026-12-28T10:30:00+08:00'
archived_at: '2026-12-28T10:18:34+08:00'
author: 玄姐
digest: ''
content_hash: sha256:8c8a8c76bc84e82fdea31e9418381bcaa5d1f41da943a3e69a0e02cc323363c5
short_hash: c62517a5
repost_of: null
---

大家好，我是玄姐。

我在 2024 年创建了 Claude Code。此后，团队推出了大量新功能，模型本身的能力也提升了很多。

![](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSnwLtncMQaDOVSbbZicpbZk9OJ68JEByuusiaaeoTWBEfG485Q0T0Z8oKrACeIvCUSjqhQnicFSJhvhUQF5Mk0cyuTD4icDZtewfvA/640?wx_fmt=png&from=appmsg)

距离我上次分享自己如何使用 Claude Code，已经过去很久了，很多事情都发生了变化。我现在的使用方式，也和一年前大不相同。

![](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSn8slTHib0unVw2OYAhFV0ic7QibHa8MY8QZ11xibEibG0GbL2MUe3HeN4ZibibMpwWiaOE9wcFSJg1GJC52iaZyGKo2gbNDwdDSLZNPhqk/640?wx_fmt=png&from=appmsg)

所以，我重新整理了一份。这就是我如今使用 Claude Code 的方式。

![](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSnqxOBsDJqRlHq5ZicuAs87v4JTwsD5l0wMnS01h5fKuI9oHv6zEPDy6yBNvibNyCRKg872UgODQotnXAY3Hibvv5HhYQiacCrbkHU/640?wx_fmt=png&from=appmsg)

PS：AI 更多案例深入免费学习去这里，扫码直达官网：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSmRdiaCtliaqZ29KkvdxIkriaLV0q0JwsQVCjPAgqbHCPVic9KtrOVO5XWH1oevoLOqzujCJu3gy4XuHUfvavChhk04w8XkIGiamUEQ/640?wx_fmt=png&from=appmsg&watermark=1&wxfrom=5&wx_lazy=1&tp=webp#imgIndex=1)

```
1.打开 AITutor 新一代 AI 原生学习伙伴：www.aiaitutor.com 2.在首页输入"你想学习的AI知识” 就能看到更详细更丰富案例。3.包含了图文、视频、播客、闪卡、代码、测验等9种学习模态。
```

# 1、我 95% 的工作在 Projects 中完成，5% 在 Tag 中完成

过去，我会打开一堆终端标签页，在同一个代码仓库的多个本地检出之间来回切换，确保各个 Claude 实例都不会卡住。但习惯这样工作的人都知道，这种方式很容易让人疲惫：注意力被切得支离破碎，大量时间都花在切换标签页上，而不是真正完成工作。

Projects 很好地解决了这个问题，也是我如今最喜欢的写代码方式。我会同时推进几个 Projects，并交给它们一些大任务，比如截图里的“构建一个本地出口代理”。随后，Claude 会调度子代理完成工作，需要帮助时再把问题抛给我。这样，它同一时间能完成的工作比单个会话多得多，我也不用一直守着，随时帮它解除阻塞。

不使用 Projects 时，我会在 Slack 里使用 Tag。我现在已经很少用 CLI 了，不过很多同事仍然更喜欢它。没有一种方式适合所有人，每个人的习惯都不同。

如果你想试试，可以在 Claude 桌面应用的 Code 标签页中创建一个 Project。

# 2、我把所有工作都放在云端运行

两年前，Claude Code 最迷人的地方，是它能在本地运行。但时间一长，我遇到了不少痛点：必须一直开着笔记本电脑；必须维护多个本地代码检出，还要记得清理旧的 Git worktree；甚至因为并行运行太多 tsc，把笔记本电脑搞崩过。

大约 6 个月前，我把所有工作都切到了云端运行，之后再也没想过换回去。完成一些前期设置后，这些痛苦都消失了。Claude 可以无人值守地运行数小时、数天甚至数周，不需要我一直盯着。

对于只能在本地完成的任务，我仍然会使用本地会话，比如调试缓慢的 Wi-Fi、清理硬盘。除此之外，其他所有工作都在云端完成。

# 3、我对所有任务都使用 auto mode

如果你已经厌倦了在 Claude 询问能否运行某条命令时，不停地点“可以、可以、可以”，那么 auto mode 就是解决方案。它会调用另一个 Claude，判断是否允许某次工具调用。这样，Claude 就能连续运行更长时间，不需要你一直守在旁边。

auto mode 免费，所有套餐默认都包含。现在，它已经能很准确地放行那些你本来就会允许的命令，同时避免不必要的拦截。

而且，它会越用越聪明。如果 auto mode 拦截了某条不该拦截的命令，运行 /permissions，告诉它这次放行，或者以后都放行。

# 4、我会让 Claude 有办法检查自己的工作

这可能是一年前的那条建议中，直到今天仍然同样重要的一条。

让 Claude 有办法对自己的工作进行端到端测试，这一点极其重要。无论是使用 Claude 桌面应用内置的 iOS 模拟器、通过 Claude Chrome 扩展在你的网站上实际点击操作，还是提供一种方法，让它启动一个运行着你服务的 Docker 容器，都可以。

如果 Claude 能验证自己的工作，你得到的结果会好得多。这样，它就能发现 bug、测试边界情况，并修复视觉上的不一致。

实现这一点最好的方式，是创建一个名为 verify 的 Skill，并在其中写好操作说明。把这个 Skill 放到相关的 .claude/skills/ 文件夹中。代码库里可以有任意多个这样的 Skill，甚至可以相互嵌套。Claude 会知道该调用哪一个。

# 5、我大量使用 Routines

Routines 可以让 Claude 按预定计划工作，不需要你随时查看。我每周都会用 Routines 处理大量维护类任务：

- 删除无用代码
- 对应用进行模糊测试，寻找崩溃问题
- 把已上线的实验固化到代码中
- 修复不稳定测试
- 提升 CI 速度
- 减小构建产物体积
- 保持文档更新
- 等等

要启动一个 Routine，直接告诉 Claude 或 Tag 就行。你不需要花很长时间打磨所谓完美的提示词，Claude 能明白你的意思。

# 6、我告诉 Claude 我要什么，但不会规定得过细

使用旧模型时，你必须一步一步、精确地告诉 Claude 你要什么，并仔细盯着进度。否则，它就不会按你的想法做。

现在，你只需要像给同事布置任务一样，给 Claude 一个高层级的提示词。比如，你想让 Claude 修复不稳定测试。

不好的提示词：

“检查 tests/unit/ 中的每个单元测试，每个都运行 5 次，找出不稳定测试。把结果记录到 results.txt。然后启动一个新的 Agent 逐项检查结果。再把列表给我，由我确认后告诉你修哪些测试。”

好的提示词：

“修复所有不稳定测试的根因。利用 CI 数据找出这些测试。务必全面排查。每周执行一次。”

# 7、我把自己的工具和 MCP 都交给 Claude

Claude 做出错误判断或缺乏全局观，往往是因为上下文不够。每次遇到这种情况，我都会问：如果要把这件事做得更好，Claude 当时还需要哪些上下文？

久而久之，我固定配置了一批 MCP，让 Claude Code 在每个会话中都能访问：GitHub、Datadog、Slack、BigQuery、Google Docs，以及其他一些工具。这些都是我们工作中使用的工具。把它们接入 Claude 后，它看到的上下文就和我一样。

在这里配置你的 MCP：

# 8、我把产品原则、设计原则和威胁模型记录在代码库中

另一类我越来越觉得重要的上下文，是我们构建每个产品时所遵循的一整套原则。我已经开始尝试把这些内容放进代码仓库：

- docs/PRODUCT.md
- docs/DESIGN.md
- docs/SECURITY.md

这是一种很有用的方式，可以让团队成员和 Claude 共享这些原则。这样，模型就会按照我们的方式做事，而不是按照它自己设想的产品运作方式来做。

威胁模型尤其有用。没有威胁模型，Claude 可能会按最坏情况进行假设，表现得过于保守。把你在安全方面真正关心的问题写清楚后，Claude 往往能做出好得多的决策。

# 9、我把代码评审、PR 跟进维护和审批都自动化了

在 Anthropic，我们的大部分代码评审、PR 跟进维护，以及 PR 审批，都由 Claude 完成。这里的跟进维护，包括修复测试和构建、处理评审意见，让 PR 最终能够合入。

这不仅减轻了人的评审负担，有些出人意料的是，它还提升了可靠性和质量，因为 Claude 的评审比人做得更细致。

你可以自行选择评审的投入档位，也可以在会话中通过 /code-review medium 运行评审，或者换成其他档位。如果想便宜、快速，就使用 low 档。我个人会把所有评审都放在 CI 中运行，但有些人更喜欢把它作为 Code 会话的一部分。

```
https://claude.dev/blog/solving-code-review-at-anthropic/
```

```
https://claude.com/product/code-review
```

# 10、我用 Claude 优化一切

从 Opus 4.8 开始，我发现 Claude 非常擅长优化。我到处都在用它，从缩短 CI 时间、减小构建产物体积，到提升产品性能。

尤其重要的是，要把这一点和第 4 条结合起来，这样 Claude 就能对自己的工作进行性能分析和端到端测试。

例如：

- “把 CI 耗时的第 90 百分位数优化到 5 分钟以内，并每周持续调优。”
- “让我点击蓝色按钮后，页面能在 500 毫秒内加载完成。持续迭代和测试，直到达到这个目标。”

# 11、我很喜欢让 Claude 生成讲解视频和 Artifacts

当我在新的代码库里工作，或者让 Claude 构建复杂系统时，我喜欢通过交互式 Artifacts 和视频，从宏观层面理解代码。Claude 非常擅长生成这些内容！

这种感觉就像和一个人站在白板前结对讨论。我可以继续追问，让 Claude 解释方案取舍、关键决策、核心系统等问题。

我也经常把这些 Artifacts 放进代码评审中，并分享给同事，用来讨论技术设计。

这里有一个来自我某个开源仓库的示例：

```
https://claude.ai/code/cshk_01VZTty5FLrbx8apND1fHQ1ZV71VoPrsZAZu2qhLPSMsGz
```

# 12、我会让 Claude 去做那些我认为太难的事

好，最后一条，也是我认为大家最容易理解错的一条。

很多人现在使用 LLM 的方式，仍然和刚开始接触时一样。但问题是，每当新模型发布，Claude 都会变得更聪明，而这个周期只有几个月！如今你可以交给 Opus 5.6 的工作，和 Opus 4 能完成的小任务相比，已经完全不是一个量级。

下次向 Claude 提需求时，试着把你原本想让它做的事情再放大一个量级。

与其让它修一个测试，不如让它修好所有测试，并持续保证它们不再出问题。

与其让它修一个 bug，不如让它盯着你的反馈队列，逐个修复并验证每个 bug。

与其让它只搭建系统的一小部分，不如让它设计并构建整个系统，同时在关键架构决策上让你参与，由你来把控方向。

如果 Claude 暂时还做不到，过一两个月再试一次。你可能会收获意想不到的惊喜。

希望这些内容对你有帮助！你有哪些使用 Claude Code 的技巧？

```
原文链接：https://x.com/bcherny/status/2135821781680509089
```

AITutor 福利：AITutor 每个人的 AI 原生学习伙伴，业界最丰富 AI 实践和案例，4600+ 门多模态 AI 课程、7×24 小时 AI 导师已全面开放，快来免费体验吧。

- 打开 AITutor，新一代 AI 原生学习伙伴：www.aiaitutor.com
- 在首页输入「你想学习的AI知识」，就能看到更详细、更丰富的案例
- 包含图文、视频、播客、闪卡、代码、测验等 9 种学习模态

扫码直达官网：

![AITutor 官网二维码](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSl6ygicb8XDGrAhyEcxua8DDTuhwc87huGeoPuTt6oQoZczEOw3IUwPicvFKgFIjSoMZs33iccqWwfTszxBeXymMa1KibmtQBAeiaLs/640?wx_fmt=png&from=appmsg&watermark=1&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=1)

13、加我微信

扫码加我👇有很多不方便公开发公众号的我会直接分享在朋友圈，欢迎你扫码加我个人微信来看👇

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/9TPn66HT932CA5vRKoEicwdIRpxfia2HPNKQIQ2zDewhkTg0AvajwLYcvlsJC3Dsa28Gjq3wIVpPichA8loOTfPRw/640?wx_fmt=other&from=appmsg&wxfrom=5&wx_lazy=1&wx_co=1&tp=webp)

加星标★，不错过每一次更新！

⬇戳”阅读原文“，立即体验 AITutor

#迭进 #AIEvoLoop #CC #ClaudeCode #AITutor #AI学习 #AI
