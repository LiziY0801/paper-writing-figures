# Paper Writing & Figures

## 单独安装论文写作 Skill

[**Paper Writing**](skills/paper-writing/SKILL.md) 可以独立使用。适合讨论论文主线、逐段中英文改稿、核对文献和实验、同步 LaTeX。需要绘图时仍可使用 [Paper Writing & Figures](skills/paper-writing-figures/SKILL.md)。

```text
$skill-installer 请安装 https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing
```

```text
$paper-writing 只改这一段，先给我看。按完整英文、自然中文、与旧稿的差别、证据位置和下段衔接来写。
```

[双语改稿示例](skills/paper-writing/references/worked-example.md) · [11 个写作提示词](skills/paper-writing/references/prompts.md) · [文献与证据模板](skills/paper-writing/assets)

## 写作与绘图综合 Skill

**用同一份证据写论文、画图、检查结论。** 一个用于机器学习与自然语言处理论文的 Codex skill，支持中文讨论、英文正文和逐段中文对照。

[English guide](README.en.md) · [15 条可复制提示词](skills/paper-writing-figures/references/prompts.md) · [94 篇读图笔记](skills/paper-writing-figures/references/atlas.csv) · [可编辑插图](examples)

下面六张 SVG 根据五篇已发表论文重新绘制。DPR 和 CoT 展示论文中的实例或数据，CLIP 展示推理流程，排名融合和自注意力用自构输入演算。每张图都附有[论文出处、图表位置和数据说明](skills/paper-writing-figures/references/methods.md)。

## 单栏案例图

左图用 [DPR 的检索案例](https://aclanthology.org/2020.emnlp-main.550.pdf#page=13)对比两种检索器返回的段落，底部单列 Natural Questions 开发集的[检索准确率](https://aclanthology.org/2020.emnlp-main.550.pdf#page=12)。右图沿着 [CoT 论文中的购物账单](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3)逐步核对两份答案，读者能看到两者相差的 4 美元是哪一笔费用。

| [DPR · 案例与总体统计](skills/paper-writing-figures/assets/case.json) | [CoT · 逐步核对一笔订单](skills/paper-writing-figures/assets/case-trace.json) |
| --- | --- |
| ![BM25 和 DPR 检索到的段落及开发集检索准确率](examples/case.svg) | ![两种规模的 PaLM 如何处理同一笔订单的小费](examples/case-trace.svg) |

## 紧凑横版 I · 自注意力

上方沿 [Transformer 的缩放点积注意力公式](https://arxiv.org/pdf/1706.03762#page=4)走完一次计算。下方选定 *fly*，左侧把点积换成权重，右侧沿用相同的词序展示每个值向量的贡献。输入向量为教学构造。

![以 fly 为查询的自注意力计算和加权求和](examples/I-compact.svg)

[构图与配色](skills/paper-writing-figures/references/layouts.md) · [横版输入](skills/paper-writing-figures/assets/I-compact.json) · [提示词 14 和 15](skills/paper-writing-figures/references/prompts.md)

## F · 一类错误中，有多少题换用大模型后答对了？

![CoT 错误分析，左侧是 20 道语义理解错误，右侧是一道铁丝分段题](examples/F.svg)

**English**　Wei et al. classified 20 of the 45 PaLM 62B errors they reviewed as semantic errors. PaLM 540B answered six of those 20 questions correctly.

**中文**　Wei 等人复核了 PaLM 62B 答错的 45 道题，其中 20 道属于语义理解错误。PaLM 540B 答对了这 20 道中的 6 道。

每个点代表一道题。右侧取其中一例，展示单位换算怎样改变答案。分母限定为这 20 道题。[原文补充材料图 9–10](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=2) · [F 输入](skills/paper-writing-figures/assets/F.json)

## H · 多融合一份排名，哪份文档升到了第一？

![用三份自构排名演算 RRF，文档 C 从第三升至第一](examples/H.svg)

沿绿色曲线看文档 C。脚本按 [Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114) 计算两份和三份排名的融合结果，分数放大 1,000 倍显示。多加一份排名会让每份文档都多一项得分，跨列应看名次变化。[H 输入](skills/paper-writing-figures/assets/H.json)

## I · CLIP 如何从图像和类别名称得到预测？

![CLIP 零样本图像分类及类别提示、余弦相似度两处细节](examples/I.svg)

沿两条分支看图像和类别文本如何变成向量，再看模型如何按余弦相似度选出类别。下方展开类别提示与向量比较。[CLIP 原文图 1](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=2) · [I 输入](skills/paper-writing-figures/assets/I.json)

## 安装

在支持 [Skill Installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md) 的 Codex 中发送以下请求。

```text
$skill-installer 请安装 https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing-figures
```

也可以从 [Releases](https://github.com/LiziY0801/paper-writing-figures/releases) 下载独立技能包，解压后把含 `SKILL.md` 的 `paper-writing-figures` 文件夹放入本地技能目录。用新对话试运行。如果环境已有同名技能，先保留原有修改。

## 试用

```text
$paper-writing-figures 先读当前项目的英文稿和实验表。帮我把引言第一段写成一个可检验的问题。
给完整英文、自然中文、与旧稿的关键差别和证据位置。先给我看，不改文件。
```

```text
$paper-writing-figures 用我的检索记录画一张 H 图，按文档 ID 配对。
先查 ICML 的构图先例，再生成可编辑 SVG 和双语图注，解释这张图能说明什么。
```

| 想解决的问题 | 入口 |
|---|---|
| 论文主线、七节可变框架、引言、相关工作、方法、结果与摘要 | [写作指南与逐句改写](skills/paper-writing-figures/references/writing.md) |
| 引文如何核验、比较如何写准、新实验回来后改哪里 | [证据与表格](skills/paper-writing-figures/references/evidence.md) · [记录表模板](skills/paper-writing-figures/assets) |
| 怎样选图、借鉴公开先例、安排正文位置 | [读图方法](skills/paper-writing-figures/references/atlas.md) · [SVG 使用指南](skills/paper-writing-figures/references/figures.md) |
| 首次尝试的收益、损失和区间如何估计 | [配对统计说明](skills/paper-writing-figures/references/paired.md) |

## 无需安装即可运行的脚本

下载或克隆本仓库后，在仓库根目录执行。脚本使用 Python 3.9+ 标准库，不需要 API 密钥。查图、计算统计量与生成 SVG 均可离线运行，打开论文原文需要联网。

```bash
python skills/paper-writing-figures/scripts/find_figures.py --style H --venue ICML ranking
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/case.json out/case.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/case-trace.json out/case-trace.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/I-compact.json out/I-compact.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/F.json out/F.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/H.json out/H.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/I.json out/I.svg
python skills/paper-writing-figures/scripts/paired_outcomes.py skills/paper-writing-figures/assets/paired-demo.csv
python -m unittest discover -s tests
```

六张 SVG 中的文字和图形可继续编辑。渲染器适合示例中的布局，真实计算若有不同的分支、平局或候选增删，请按指南调整结构。配对统计脚本另用一组 12 条查询、两个种子的虚构数据演示分层抽样，与上方六张图相互独立。

## 图例来源与适用范围

从 [ACL 2026 主会长文](https://aclanthology.org/volumes/2026.acl-long/)、[ICML 2026 主会](https://proceedings.mlr.press/v306/) 和 [ICLR 2026 主会](https://proceedings.iclr.cc/paper_files/paper/2026) 分别选取 24、28、42 篇正式论文，每篇记录一张图。重点关注智能体、推理、规划和检索。库内含 17 张案例图、39 张流程图、38 张混合图的原文链接、图号、页码和中文读图笔记。

F、H、I 是本项目归纳的构图方法，样本与分类都经过人工选择。请自行核对目标会议当年要求与引用原文。公开仓库仅收录演示材料、模板、脚本和原创读图笔记，不分发论文 PDF 或原图。
