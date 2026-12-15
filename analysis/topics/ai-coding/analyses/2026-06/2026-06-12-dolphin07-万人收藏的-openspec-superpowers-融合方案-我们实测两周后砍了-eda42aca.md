---
schema_version: 1
article_uid: dolphin07:2026-06-12:eda42aca
account: dolphin07
article_title: 万人收藏的 OpenSpec + Superpowers 融合方案，我们实测两周后砍了
published_at: '2026-06-12T19:27:12+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484206&sn=0693e575a7c3b6047ae25fac3b8d843e
article_path: accounts/dolphin07/articles/2026-06/2026-06-12-万人收藏的-openspec-superpowers-融合方案-我们实测两周后砍了-eda42aca.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:35:00+08:00'
ingested_at: '2026-12-16T00:20:56+08:00'
analyzer: workbuddy-manual-init
summary: 团队实测两周、三次完整测试后下线 OpenSpec+Superpowers 融合方案：两套完整闭环结构重叠导致 1+1<1，正确路径是按需分档的渐进式与独立验证，而非拼装工具。
key_points:
- OpenSpec 与 Superpowers 都是从 Intent 到 Code 的完整闭环，叠加后设计文档重叠、真相源冲突（Spec truth vs 测试 truth）、多层审批互相打架。
- 1+1 不到 2 连 1 都没守住：比单用 Superpowers 更慢更贵；融合受追捧源于收藏安全感、加法传播性与“单独有道理=叠加有道理”的错觉。
- 识别缝合怪可用三个测试（含删掉一个工具是否天然补位）；正确路径是渐进式主干+按需求分档+左 Context/右 Eval+独立闸门。
claims:
- key: c1
  kind: data
  statement: 作者团队对 OpenSpec + Superpowers 融合方案做了两周 pilot、三次完整实测后将其下线：结果 1+1<1，比单用 Superpowers 更慢、更贵；该方案此前在社区因“终极融合工作流”获得过万收藏。
  evidence: 文章开头与第二节直接给出两周 pilot、三次实测、下线决定及“1+1 还不到 1”的结论；并说明最初针对需求层 Spec 散落与执行层质量不稳两个痛点引入。
  confidence: medium
  scope: 作者团队两周融合方案试点
  relation: new
  targets: []
  note: 样本小、无对照实验。
- key: c2
  kind: conclusion
  statement: 融合失败并非集成 bug，而是两套完整方案的结构重叠：OpenSpec 与 Superpowers 都覆盖 Intent→Code，导致 design.md 产出重叠、真相源冲突（OpenSpec 认为 Spec 是 truth，Superpowers 以测试为准）以及多层审批重复；两个世界观一个已不成立（Spec 不是 truth 而是待验证 claim），各退半步不可行，重叠的解法是删而非粘。
  evidence: 文章第二、三节列出三处重叠与症状、两套世界观冲突；指出 Spec 与代码不一致时永远听测试，spec 沦为没人看的文档；并提出“为什么缝合怪受追捧”的三个心理陷阱。
  confidence: high
  scope: 多工具叠加的 AI 研发流程设计
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 识别“缝合怪”可看工具是否重叠、同步是否靠人肉，并用“删掉一个工具看另一个是否天然补位”等测试；正确路径不是缝合，而是渐进式：主干按需求分档 + 左端补 Context、右端补 Eval 的增强层 + 独立验证闸门（不许生成者自证）。
  evidence: 文章第四至六节给三个陷阱、三个测试与正确路径（6.1 主干按需求分档、6.2 ASD 左 Context 右 Eval、6.3 独立闸门、6.4 自检），末尾称“好的工具链是删出来的”。
  confidence: medium
  scope: SDD 工具链组合与渐进式方案
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-058
  targets: []
- key: c2
  relation: new
  claim_id: C-059
  targets: []
- key: c3
  relation: new
  claim_id: C-060
  targets: []
open_questions:
- 两周 pilot、三次测试的规模与测量口径未披露；“好工具链是删出来的”是作者经验判断，不同团队适配性待验证。
---

## 文章速览

- **研究问题 / 背景**：社区流行把 OpenSpec 管 What、Superpowers 管 How 缝成“完全体”，收藏过万；作者团队实测后为何决定下线？
- **方法与材料**：作者团队两周 pilot、三次完整实测的复盘，对照融合方案设计初衷与冲突现场，给出识别缝合怪的方法与替代架构。

## 核心观点与论证

融合方案最初解决两个真实痛点：需求层 Spec 散落（OpenSpec 活基线）与执行层质量不稳（Superpowers 的 TDD/评审纪律），看起来正交且全票通过设计评审。但实际运行处处打架：两个工具都产出 design 文档、都有完整流程；一个以 Spec 为 truth，一个以测试为 truth；多层审批与状态同步让流程更重。作者认为问题不在集成细节，而在结构重叠：两个“完整方案”不能各退半步融合，重叠只能删除。作者也反思这类缝合怪为何传播性强：收藏提供安全感、加法易传播、人们把“单独有道理”误当“叠加更有道理”。

## 关键结论、数据与事实

- 试点结果：两周、三次完整实测后下线；1+1<1，比单用 Superpowers 更慢更贵。
- 三处冲突：design 文档归谁、Spec truth vs 测试 truth、多层审批重复。
- 三个陷阱：收藏安全感、加法传播性、单独有道理≠叠加有道理。
- 替代：渐进式按需求分档 + 左 Context 右 Eval 增强 + 独立验证闸门；三个测试识别工具重叠。

## 对团队 / 业务的启示

选型时先画清工具的职责边界与事实源，避免同时引入两个覆盖同一闭环的方案；对社区爆款先做小范围实测并与现有方案对照（速度、成本、冲突次数），不要因收藏量或“全都要”幻觉直接全员推广。工具链优化优先做减法，让上下文与评测补在真正缺口上。

## 局限、争议与待验证

两周 pilot 规模小、无正式对照，结论可能受团队熟练度影响；作者团队已有 Superpowers 使用惯性，对 OpenSpec 的评价可能有偏向。文章在推广其渐进式/ASD 方案，存在立场。“好工具链是删出来的”适合强模型/成熟团队，对需要强规格治理的合规场景未必普适。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；与《万字长文：SSD 工程方案》《SDD 五个常识全错》《Superpowers 效率复盘》同系列，可与 Claude Code 规则减法结论互参。
