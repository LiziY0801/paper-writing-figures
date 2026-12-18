# Paper Writing & Figures

**用同一份证据写论文、画图、检查结论。** 一个用于机器学习与自然语言处理论文的 Codex skill，支持中文讨论、英文正文和逐段中文对照。

[English guide](README.en.md) · [15 条可复制提示词](skills/paper-writing-figures/references/prompts.md) · [94 篇读图笔记](skills/paper-writing-figures/references/atlas.csv) · [可编辑插图](examples)

一条查询原先找不到闭馆后的还书说明。扩展检索之后，正确文档排到第一。怎样让读者看清发生了什么，又不把一个例子写成普遍结论？下面用同一组虚构的馆藏检索数据演示。

## 两种新画法

**单栏案例图**从一个具体任务出发。先看问题、证据和两种选择，再解释是哪一步改变了结果。左图有共同分母，用累计覆盖收尾。右图只跟踪一个查询，展示事件顺序。分段说明可保留字母或单独使用。

| [累计覆盖版输入](skills/paper-writing-figures/assets/case.json) | [事件版输入](skills/paper-writing-figures/assets/case-trace.json) |
| --- | --- |
| ![检索案例与同一子集的累计覆盖](examples/case.svg) | ![检索事件与同一份文档的分数变化](examples/case-trace.svg) |

**紧凑横版 I** 让原始检索走上方旁路，扩展检索沿主行进入合并点。下方解释短语匹配和同一文档的分数合并。

![紧凑横版 I 的检索流程与两处局部计算](examples/I-compact.svg)

[两种版式的画法和配色](skills/paper-writing-figures/references/layouts.md) · [横版输入](skills/paper-writing-figures/assets/I-compact.json) · [可复制提示词 14 和 15](skills/paper-writing-figures/references/prompts.md)

## 从一段结果开始

**English**　Across 50 queries, the number of correct first results rose from 30 to 34. Expansion brought the correct document to the top for seven queries and displaced it for three.

**中文**　50 条查询中，首位命中的数量从 30 条增至 34 条。扩展查询让 7 条原先未命中的查询首位命中，也让 3 条原先命中的查询失去了首位。

**核对**　首位命中率从 60% 升到 68%，提升 8 个百分点。单看这两个百分数只能算净增 4 条。要写出新增 7 条、损失 3 条，还要核对逐条配对记录。

### F　这个案例有多常见？

![F 图用 20 个查询的点阵和一个具体问题解释找回的 7 条查询](examples/F.svg)

从 50 条查询中筛出原先未命中的 20 条，只在这 20 条里数新增命中。右侧把同一条输入的两种返回结果排在一起。查看 [F 输入](skills/paper-writing-figures/assets/F.json)。

### H　同一个对象去了哪里？

![H 图按同一文档追踪名次，夜间还书说明从第三升至第一](examples/H.svg)

用稳定 ID 连接前后的文档。名次交给纵向位置、身份交给文字和曲线。查看 [H 输入](skills/paper-writing-figures/assets/H.json)。

### I　结果在哪一步发生变化？

![I 图在主流程下方展开同义词检索和重复文档合并](examples/I.svg)

先沿主线读完输入到输出，再看同义词与去重规则。两次检索给同一文档的分数分别为 0.59 和 0.94，合并后取较高值。查看 [I 输入](skills/paper-writing-figures/assets/I.json)。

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

六张 SVG 中的文字和图形可继续编辑。渲染器适合示例中的布局，真实计算若有不同的分支、平局或候选增删，请按指南调整结构。配对统计脚本另用一组 12 条查询、两个种子的虚构数据演示分层抽样，与上方 50 条查询的例子相互独立。

## 图例来源与适用范围

从 [ACL 2026 主会长文](https://aclanthology.org/volumes/2026.acl-long/)、[ICML 2026 主会](https://proceedings.mlr.press/v306/) 和 [ICLR 2026 主会](https://proceedings.iclr.cc/paper_files/paper/2026) 分别选取 24、28、42 篇正式论文，每篇记录一张图。重点关注智能体、推理、规划和检索。库内含 17 张案例图、39 张流程图、38 张混合图的原文链接、图号、页码和中文读图笔记。

F、H、I 是本项目归纳的构图方法，样本与分类都经过人工选择。请自行核对目标会议当年要求与引用原文。公开仓库仅收录演示材料、模板、脚本和原创读图笔记，不分发论文 PDF 或原图。
