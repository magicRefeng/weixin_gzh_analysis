---
schema_version: 1
article_uid: alitech:2026-12-16:ba55d49d
account: alitech
article_title: Qwen-SVG：统一代码表征，码出万形万声
published_at: '2026-12-16T18:01:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg4NTczNzg2OA%3D%3D&idx=1&mid=2247513100&sn=aa328f15757365ee6fee2d285fa52ca2
article_path: accounts/alitech/articles/2026-12/2026-12-16-qwen-svg-统一代码表征-码出万形万声-ba55d49d.md
topic: foundation-models
topic_title: 基础大模型与前沿研究
analyzed_at: '2026-12-17T07:10:00+08:00'
ingested_at: '2026-12-17T06:36:41+08:00'
analyzer: workbuddy-daily-auto
summary: Qwen-SVG 探索用一份纯 SVG 代码统一生成视觉、语言与音频，把多模态世界从隐式连续信号转为可读、可编辑、可执行的结构化代码。
key_points:
- 核心主张是模态间需要显式、统一且可解释的表征：视觉用路径与渐变与动画变换，语言用 text 排版或 path 书法，音频用分窗量化余弦系数加噪声包络。
- 四类代码（CodeImage/CodeVideo/CodeLanguage/CodeAudio）可写入同一份 SVG，经浏览器渲染与 JavaScript 解码呈现完整音画场景。
- 音频走 MDCT 类 C-DCT 编码：16 kHz、64 毫秒窗长、32 毫秒步长，示例用 107 行代码重建 73,168 个采样点。
- 作者定位其为初步探索，受限于 SVG 的表达边界，尚不足以刻画真实世界全部复杂性。
claims:
- key: c1
  kind: viewpoint
  statement: 多模态生成需要显式、统一且可解释的表征：视觉与音频通常被映射到隐空间后语义隐晦，把多模态内容直接写成纯 SVG 代码可使其可读、可编辑、可组合、可执行。
  evidence: 文章开篇指出“语言以符号承载显式语义，视觉以像素记录时空变化，音频以波形刻画声学动态……视觉与音频通常需映射至隐空间，其表征往往隐式且难以解释”，据此提出 Qwen-SVG 以纯代码表征实现视觉、语言与音频统一生成。
  confidence: medium
  scope: 多模态生成模型的表征范式探索（阿里 Qwen 团队方案）
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: Qwen-SVG 把多模态内容统一写进一份 SVG：用 path/linearGradient 与 animateTransform 描述图像与动作，用 text 或 path 描述排版与书法，用 cosine/band 元素描述声音，使同一文件经浏览器渲染与 JS 解码同时输出图像、动画、字幕与音频。
  evidence: 文章给出示例：CodeImage 描绘哆啦 A 梦与茶杯外观，CodeVideo 驱动举杯，CodeLanguage 呈现对白字幕，CodeAudio 表征角色语音，四类代码写入同一份 SVG 文件；并分别说明各模块使用的 SVG 元素与关键帧、ink/median 路径等细节。
  confidence: medium
  scope: Qwen-SVG 示例与官方演示案例
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: Qwen-SVG 的音频部分把波形转为可解码的频率成分：基于 MDCT 的 C-DCT 以重叠短窗编码量化余弦系数（16 kHz、窗长 64 毫秒、步长 32 毫秒），并以 band 描述低幅噪声包络、gainOffsetDb 控制增益。
  evidence: 文章“从余弦分量到音频波形”一节说明分窗与编码规则，示例 <cosine at="9.536s" gainOffsetDb="-20" bins="50:-9"/>；普通话样例由 107 行代码重建出 73,168 个采样点，由 JavaScript 解码器合成并重叠相加。
  confidence: medium
  scope: Qwen-SVG 语音、音效与音乐样例
  relation: new
  targets: []
  note: ''
- key: c4
  kind: viewpoint
  statement: Qwen-SVG 被作者定位为受限于 SVG 表达边界的初步探索，尚不足以刻画真实世界全部复杂性；其意义在于开启“代码作为连接感知、推理与行动的统一媒介”的方向。
  evidence: 总结部分自述“受限于 SVG 的表达边界，Qwen-SVG 尚不足以刻画真实世界的全部复杂性，它只是一次初步探索”，并希望推动多模态生成从“感知层面的逼真”迈向“语义层面的统一”。
  confidence: medium
  scope: 阿里 Qwen 团队对自身工作的定位
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-011
  targets: []
- key: c2
  relation: new
  claim_id: C-012
  targets: []
- key: c3
  relation: new
  claim_id: C-013
  targets: []
- key: c4
  relation: new
  claim_id: C-014
  targets: []
open_questions:
- 正文未给出量化评测指标、基线与消融，生成质量与同类隐空间方法如何对比待技术报告核对。
- SVG 代码随视频时长增长带来的 token 成本与渲染性能未讨论。
---

## 文章速览

- **研究问题 / 背景**：多模态智能的核心挑战是模态间语义对齐；语言是显式符号，视觉是像素、音频是波形，后两者通常映射到隐空间，表征隐式且难解释。
- **方法与材料**：阿里 Qwen 团队提出 Qwen-SVG，以纯 SVG 代码统一生成视觉、语言与音频，并用哆啦 A 梦喝茶对白（图像+动作+字幕+语音）、蝴蝶动画、英文诗与《春晓》书法、童声配音与单簧管圆舞曲等样例展示；文中附主页、技术博客、GitHub 与技术报告链接。

## 核心观点与论证

文章的论证链是：视觉与音频依赖隐空间表征 → 隐式不可解释、不可编辑 → 需要显式统一表征 → SVG 作为既有标准文本格式且可由浏览器直接渲染，成为候选媒介 → 将图像、动画、文字、音频分别编码为 SVG 元素与参数，使内容和结构一一对应、可直接修改。作者强调这不是单纯换输出格式，而是让模型“构建能够被理解、修改和运行的世界描述”。

## 关键结论、数据与事实

- **视觉（CodeImage / CodeVideo）**：用 `<path>` 与基本图形构成物体，`<linearGradient>` 描述光影材质，`<g>` 按部件组织；动作由 `<animateTransform>` 或 CSS `@keyframes` 控制。
- **语言（CodeLanguage）**：`<text>` 保留可编辑的多语种排版；`<path>` 以 ink 轮廓与 median 笔顺描述书法字形。
- **音频（CodeAudio）**：`<cosine>` 存储分窗量化余弦系数、`<band>` 描述低幅噪声背景能量包络；普通话样例 16 kHz、窗长 64 ms、步长 32 ms，示例代码 `<cosine at="9.536s" gainOffsetDb="-20" bins="50:-9"/>`；107 行代码重建 73,168 个采样点。
- **统一场景**：四类代码写入同一 SVG 文件，浏览器渲染 + JavaScript 音频解码即可呈现完整音画场景。
- **边界**：作者自述 SVG 表达边界有限，仅为初步探索。

## 对团队 / 业务的启示

- 若在探索多模态生成数据的可控编辑，显式代码表征提供了另一种思路：输出可直接 diff、局部修改、逐构件定位，而非整图重生成。
- 音频用“正弦/余弦系数 + 噪声包络”的混合参数化把语音、音效、音乐放在同一可解释空间，对需要精确控制时长的音效合成有参考价值。
- 适合关注方向与思路，不宜据此判断可直接投入生产。

## 局限、争议与待验证

- 正文没有量化评测（如 FID/CLIP、语音可懂度、人工偏好）与基线对比，技术报告虽给出链接但本分析未核对报告内容。
- 长视频或复杂场景下 SVG 文本体量、生成 token 成本与浏览器渲染性能未讨论。
- 与 LongCat-2.5 等把视觉离散为 token、仍由主干模型输出多模态信号的做法路径不同，孰优取决于下游任务与成本。

## 关联阅读

- 同专题 C-002：LongCat-2.5 以多层级离散 token 统一处理视觉与文本输入；本文连音频也一并纳入显式代码表征，是“统一 token 化”之外的另一条统一表征路线。
- 同专题 C-009：LTS-Agent 面向流式语音 Agent 的推理调度；本文关注的是声音本身的表征与重建。
