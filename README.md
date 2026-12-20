# Paper Writing & Figures

两套 Skill 都从首稿开始使用 LaTeX。先预览，确认或明确要求后同步中英文 `.tex`，交付可编辑源码和编译得到的 PDF。

## 单独安装论文写作 Skill

[**Paper Writing**](skills/paper-writing/SKILL.md) 可以独立使用。适合讨论论文主线、逐段中英文改稿、核对文献和实验、同步 LaTeX。需要绘图时仍可使用 [Paper Writing & Figures](skills/paper-writing-figures/SKILL.md)。

```text
$skill-installer 请安装 https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing
```

```text
$paper-writing 只改这一段，先给我看。按完整英文、自然中文、与旧稿的差别、证据位置和下段衔接来写。
```

[双语改稿示例](skills/paper-writing/references/worked-example.md) · [11 个写作提示词](skills/paper-writing/references/prompts.md) · [文献与证据模板](skills/paper-writing/assets)

## 从起稿到投稿

两个 Skill 都可以单独完成以下步骤。所有项目记录留在对应课题目录。

| 场景 | 用法 |
|---|---|
| [起稿与换会话](skills/paper-writing/references/project.md) | 有模板沿用模板。没有模板时创建可编译的双语 LaTeX 工程。记录作者确认的段落、证据、待核事项和下一步。 |
| [补实验](skills/paper-writing/references/results-update.md) | 对比前后两份主张表，先标出评测口径变化，再定位两版稿中的旧数字和相关段落。 |
| [核对引用](skills/paper-writing/references/citation-check.md) | 比较文献总表、BibTeX、英中引文键和核验记录。回到原文判断是否支持具体论断。 |
| [模拟审稿](skills/paper-writing/references/review.md) | 分别审读贡献、方法和实验，将修改分为改写、重算、补实验。 |
| [投稿检查](skills/paper-writing/references/preflight.md) | 查交叉引用、编译日志和 PDF 页数，可选匿名检查。版面和当年会议要求仍需人工终读。 |

在仓库根目录用空路径试运行。脚本需要 Python 3.9+，编译需要 Tectonic 或 latexmk 与 XeLaTeX。检查 PDF 需 PyMuPDF。只核对源码可用 `--source-only`。

~~~sh
python skills/paper-writing/scripts/project.py init PaperA
python skills/paper-writing/scripts/project.py build PaperA
python skills/paper-writing/scripts/project.py resume PaperA
python skills/paper-writing/scripts/preflight.py PaperA --json
~~~

## 写作与绘图综合 Skill

**用同一份证据写论文、画图、检查结论。** 一个用于机器学习与自然语言处理论文的 Codex skill，支持中文讨论、英文正文和逐段中文对照。

[English guide](README.en.md) · [16 条可复制提示词](skills/paper-writing-figures/references/prompts.md) · [94 篇读图笔记](skills/paper-writing-figures/references/atlas.csv) · [构图与复审](skills/paper-writing-figures/references/figure-review.md) · [参数化示例](examples)

### 双路方法图与可编辑连线

这张图根据 [CLIP 论文图 3](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3) 重画训练过程。输入是合成的，方框标记配对目标。第二行中，最高分和目标落在不同的格子。虚线箭头连接只在训练时计算的损失。

![CLIP 训练示意图](examples/method/clip-training.png)

[方法图指南](skills/paper-writing-figures/references/method-diagrams.md) · [可编辑 PPTX](skills/paper-writing-figures/assets/method/clip-training.pptx) · [可编辑 SVG](skills/paper-writing-figures/assets/method/clip-training.svg) · [Draw.io 源文件](skills/paper-writing-figures/assets/method/clip-training.drawio) · [输入与路径定义](skills/paper-writing-figures/assets/method/clip-training.json)

绘图流程借鉴 [draw-in-method](https://github.com/Haohaha-11/draw-in-method) 的方法。先按论文和代码定义计算路径，再核对图中模块、方向与训练支路。示例和实现独立编写。此导出器支持示例中的 SVG 图元子集。

[原生 PowerPoint 导出](skills/paper-writing-figures/references/powerpoint.md)保留分组、文字和绑定连线。样图可直接编辑。用自己的方法图生成 PPTX 时，需要 Node.js 和本地可用的 `@oai/artifact-tool`。在仓库根目录运行以下命令。

~~~sh
python skills/paper-writing-figures/scripts/method_pptx.py skills/paper-writing-figures/assets/method/clip-training.json out/clip-training.pptx
~~~

### 六张正文示例

下面六张 SVG 根据五篇已发表论文重新绘制。DPR 和 CoT 展示论文中的实例或数据，CLIP、排名融合和自注意力三图用自构输入演算，均在图内标注。每张图都附有[论文出处、图表位置和数据说明](skills/paper-writing-figures/references/methods.md)。

下方展示由同一套脚本生成的[六张正文图](examples)。安装包包含[可编辑的同版 SVG](skills/paper-writing-figures/assets/paper)，换数据时用 JSON 重新生成。[绘图引擎](skills/paper-writing-figures/references/engine.md)另提供五种配色、三种统计图、矢量 PDF 和灰度校样。

<details>
<summary>可选混合字体 · 查看 CLIP 与自注意力样图</summary>

用 `--typography mixed` 将简短提示语、词元和解释性标注设为手写体。标题、算子、刻度和数字沿用常规字体。默认值为 `standard`。下方两张合成示例另用 `--view focus` 逐行对齐。两个选项可以独立使用。

[CLIP 可编辑 SVG](skills/paper-writing-figures/assets/mixed/clip.svg) · [自注意力可编辑 SVG](skills/paper-writing-figures/assets/mixed/attention.svg) · [绘图命令与字体说明](skills/paper-writing-figures/references/engine.md)

![CLIP 提示语和类别使用手写体](examples/mixed/clip.png)
![查询词与三个键使用手写体，权重保留常规数字](examples/mixed/attention.png)

~~~text
$paper-writing-figures 用混合字体画这张图，保持现有布局，给我看相同栏宽的手写标注版和常规版。
~~~

</details>

要先判断插图哪里显空、哪些编码可能引起误读，可以这样提要求。

~~~text
$paper-writing-figures 按实际栏宽复审这张图。先不改文件，指出最容易误读的地方、需要保留的留白，以及最小的改法。
~~~

## 单栏案例图

左图用 [DPR 的检索案例](https://aclanthology.org/2020.emnlp-main.550.pdf#page=13)对比两种检索器返回的段落，下划线标明重复地名。核数版另列 Natural Questions 开发集的[检索准确率](https://aclanthology.org/2020.emnlp-main.550.pdf#page=12)。右图沿着 [CoT 论文中的购物账单](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3)从同一小计分叉，虚线与计入 4 美元小费的操作对齐。

| [DPR · 地名匹配与答案命中](skills/paper-writing-figures/assets/case.json) | [CoT · 逐步核对一笔订单](skills/paper-writing-figures/assets/case-trace.json) |
| --- | --- |
| ![BM25 和 DPR 检索到的段落与答案短语](examples/case.svg) | ![两种规模的 PaLM 如何处理同一笔订单的小费](examples/case-trace.svg) |

## 紧凑横版 I · 自注意力

从查询词 *fly* 出发，左侧是 softmax 前的分数。中间框出矩阵的同一行，右侧将加权向量首尾相接，黑色箭头指向输出。左侧的等宽线表示查询与键的对应关系，矩阵色深表示归一化后的权重。输入为教学构造，按[缩放点积注意力公式](https://arxiv.org/pdf/1706.03762#page=4)计算。

![以 fly 为查询的自注意力计算和加权求和](examples/I-compact.svg)

[构图与配色](skills/paper-writing-figures/references/layouts.md) · [横版输入](skills/paper-writing-figures/assets/I-compact.json) · [提示词 14 和 15](skills/paper-writing-figures/references/prompts.md)

## F · 一类错误中，有多少题换用大模型后答对了？

![CoT 错误分析，左侧是 20 道语义理解错误，右侧是一道铁丝分段题](examples/F.svg)

**English**　Wei et al. classified 20 of the 45 PaLM 62B errors they reviewed as semantic errors. PaLM 540B answered six of those 20 questions correctly.

**中文**　Wei 等人复核了 PaLM 62B 答错的 45 道题，其中 20 道属于语义理解错误。PaLM 540B 答对了这 20 道中的 6 道。

每个点代表一道语义错误题。左侧用括号展开 20 道题，圆点按 540B 的作答结果分组。右侧展示一道涉及单位换算的题。[原文补充材料图 9–10](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=2) · [F 输入](skills/paper-writing-figures/assets/F.json)

## H · 多融合一份排名，哪份文档升到了第一？

![用三份自构排名演算 RRF，文档 C 从第三升至第一](examples/H.svg)

沿绿色曲线看文档 C。示例按 [Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114) 计算两份和三份排名的融合结果，核数版另将分数放大 1,000 倍显示。多加一份排名会让每份文档都多一项得分，跨列应看名次变化。[H 输入](skills/paper-writing-figures/assets/H.json)

## I · CLIP 如何从图像和类别名称得到预测？

![帆船图和三条提示分别编码，再按余弦相似度选出类别](examples/I.svg)

原创帆船插图与三条类别提示分别进入两个编码器。沿着同一行读到向量和相似度，找到最高分的类别。短条在零线上下表示自构向量的正负分量，Top match 标出预测，脚本在计算余弦相似度时归一化。[CLIP 原文图 1](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=2) · [I 输入](skills/paper-writing-figures/assets/I.json)

## 安装

在支持 [Skill Installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md) 的 Codex 中发送以下请求。

```text
$skill-installer 请安装 https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing-figures
```

上述安装命令对应主分支。需要历史版本时，可以从 [Releases](https://github.com/LiziY0801/paper-writing-figures/releases) 下载独立技能包，解压后把含 `SKILL.md` 的 `paper-writing-figures` 文件夹放入本地技能目录。用新对话试运行。如果环境已有同名技能，先保留原有修改。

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

在仓库根目录执行。查图、配对统计和六张示例 SVG 使用 Python 3.9+ 标准库。统计图另需 Matplotlib 3.6+，可选的 PDF 和灰度校样使用 Node.js、Playwright 和本地 Chromium。可用 `--proof --final-width-pt 218.27` 按 77 mm 单栏试排。PyMuPDF 可进一步核对输出 PDF。详见[环境与检查范围](skills/paper-writing-figures/references/engine.md)。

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

需要核对区间、分母或印刷效果时，复制[统计图输入](skills/paper-writing-figures/assets/plots)，配置可选依赖后执行。

```bash
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/plots/interval.json out/interval.svg --palette graphite --proof
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/plots/rate-pair.json out/breakdown.svg --proof
```

六张 SVG 中的文字和图形可继续编辑。渲染器适合示例中的布局，真实计算若有不同的分支、平局或候选增删，请按指南调整结构。配对统计脚本另用一组 12 条查询、两个种子的虚构数据演示分层抽样，与上方六张图相互独立。

## 图例来源与适用范围

从 [ACL 2026 主会长文](https://aclanthology.org/volumes/2026.acl-long/)、[ICML 2026 主会](https://proceedings.mlr.press/v306/) 和 [ICLR 2026 主会](https://proceedings.iclr.cc/paper_files/paper/2026) 分别选取 24、28、42 篇正式论文，每篇记录一张图。重点关注智能体、推理、规划和检索。库内含 17 张案例图、39 张流程图、38 张混合图的原文链接、图号、页码和中文读图笔记。

F、H、I 是本项目归纳的构图方法，样本与分类都经过人工选择。请自行核对目标会议当年要求与引用原文。公开仓库仅收录演示材料、模板、脚本和原创读图笔记，不分发论文 PDF 或原图。
