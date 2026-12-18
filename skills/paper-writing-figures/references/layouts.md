# 单栏案例图与紧凑横版 I

先写读者看完后能复述的一句话。**哪一条证据改变了选择**适合单栏案例。**哪一路信息在哪里改变了输出**适合紧凑横版 I。这里的 ACL 风格是构图参考，具体尺寸与标注以当前稿件和投稿要求为准。

## 单栏案例图

用一个例子贯穿全图。先从记录中找出决策前能看到的内容，单独列出事后才知道的结果。读者从上往下读三小段，每段结束后紧跟一句短图注。

1. **任务与分歧**　顶部放一句问题或目标。任务可压缩，日志摘录保留关键原词、否定、编号和条件，截断处标出省略。用一处高亮帮读者找到线索。人物和阅读者图标只标识说话者。将两个候选紧贴证据并排放置，保持对象名称和颜色一致。
2. **决定性一步**　在同一行展示输入、改变选择的操作、输出。也可把同一状态沿实线引向真实执行，沿虚线引向独立回放，旁边直接写明证据类型。模型首选、执行记录、参考答案、离线验证必须准确区分。两条独立轨迹若历史不同，不能画成同一起点的实测分支。
3. **结果与范围**　有同一子集的统计时，标出筛选条件、总体和分母。每条底轨满宽都对应这个分母，末端写出分子和分母。只有个案时，沿真实时间顺序展示后续观测。单步成功与整项任务完成分别标记。

在含 `SKILL.md` 的目录执行。复制输入到工作目录后替换示例字段。

~~~bash
python scripts/draw.py assets/case.json out/case.svg
python scripts/draw.py assets/case-trace.json out/case-trace.svg
~~~

| 数据 | 写法 |
|---|---|
| [DPR](../assets/case.json) 与 [CoT](../assets/case-trace.json) 共用 | `style` 写 `case`。用 `task_label`、`task`、`evidence_label` 定位场景。`excerpts` 是 2–4 对短标签与证据，最后一行高亮。若调整证据顺序会改变原意，在代码中调整高亮位置。 |
| 选择及解释 | `choices` 两对标签和候选，先原选择、后对照选择。`mechanism_label` 下的 `steps` 恰好三项，`feedback` 是可核对的结果。`captions` 按段给出三行说明。 |
| `rates` | 论文只公布百分比时用 `label` 和 `scope` 标明评测集、范围和设置。`top_k` 填 2–5 对 `[k, 百分比]`，k 严格递增，百分比在 0–100 之间且不减。整条底轨表示 100%。DPR 案例取自表 7，统计另取表 5。保留公布精度，不从四舍五入的百分比反推人数。 |
| `coverage` | 填 `population`、`unit`、`subset_label`、`subset`。用 `top_k` 给 2–5 个 `[k, 累计命中数]`。同一组样本按固定排序截取前 k 项，k 递增，计数不减且不大于分母。不同设置下独立重排的点应另绘。 |
| `trace` | 填 `label` 和 2–5 对 `[步骤, 实际观测]` 构成的 `events`。`rates`、`coverage`、`trace` 三者只选一个。没有可核验的末段时，删掉该段并重新排版。 |
| 版式 | `letters` 默认 true，正文要分别回指时用 (a)(b)(c)。设 false 保留分段说明。无角色场景可将 `icons` 设 false，释放左右空间。 |

如果只知道排序和分数，可以用 [H](figures.md) 跟踪相同 ID。要把评分变化放进一张竖版实例，保留原首选和新首选两条，注明展示范围。先按未舍入分数核对运算，再展示修正和新分。其他候选由补表承载。

## 紧凑横版 I

主行只讲一次完整计算。左侧放输入和已存在的计算，中间画改变结果的几个操作，右侧放汇合与输出。若原始信息直接参与汇合，可让它从主线上方经过。用细石墨灰线表达这条旁路，新增路径用松绿。把箭头接到信息真正被使用的位置。

- **画出操作。** 原始分数与修正相加才画加号。按 ID 合并并取高分就标 max。同一算子出现两次要交代是否共享。对有界函数可用真实曲线和上下界，网络节点数若仅为示意，在图注给出真实维度或注明示意。
- **下方展开最容易误读的两处。** 自注意力示例中，左侧从一个查询和三个键算出三个权重，右侧展示相同权重怎样作用于三个值向量。用同一行对应同一个词。把最高权重的词与正在计算的查询分开标识，输出位置跟随查询。
- **按实现换结构。** 复用的是布局逻辑。若方法没有旁路、训练区、神经网络或第二次调用，直接改掉相应图元。方法图默认使用局部短标签，整图标题留给论文图注。正文需分别引用时再给局部加字母。

~~~bash
python scripts/draw.py assets/I-compact.json out/I-compact.svg
~~~

[自注意力输入](../assets/I-compact.json) 使用 `operator: "attention"`。[绘图程序](../scripts/attention.py) 按[原文公式 1](methods.md)计算单个无掩码注意力头，示例矩阵为自构数据。`tokens` 填三个不同的短词，`focus` 是从 0 开始的查询行。每个 `Q`、`K`、`V` 矩阵含三行，每行两个 −9 至 9 的整数。这里的尺寸和取值范围方便排版。矩阵按词序排列，点积除以 √2 后逐行做 softmax。计算加权和时使用完整精度，显示时保留三位小数。

[旧版双路检索](../scripts/compact_pipeline.py) 可用 `operator: "lookup"` 或省略算子。`query` 为 4 个词，`match` 取其中连续 2 个，`synonym` 为追加的 2 个词，`index` 为共享索引名。`entries` 含 4 个唯一的文档 ID 和标签。两路分数 `original`、`expanded` 均在 0–1 之间，最多两位小数。按 ID 取较高值，原始和合并后的排名各自不能有并列。

## 配色、密度和交付

| 用途 | 起始设置 |
|---|---|
| 纸面与正文 | 白底，墨色 #171F2A，石墨灰 #404D5D。少量加粗。图内短标签用无衬线，命令用等宽，分段图注用衬线。 |
| 改变后的选择或新增计算 | 松绿 #005F56，局部浅底 #E0F4ED。 |
| 原始选择或需要对比的对象 | 梅紫 #83375C，局部浅底 #F9E9F1。颜色跟随对象，另用文字、形状或线型编码。 |
| 试排 | 单栏约 234 pt，横版约 486 × 130 pt。主标签约 7–8 pt，段下说明约 9 pt，线约 0.5–0.8 pt。SVG 中 2 个坐标单位对应 1 PDF 点。 |

1. 先删重复标题、无意义图标、大色底和等高空框。缩短箭头与内边距，保留能分辨分支、上下段的留白。重排到单栏时按案例重写阅读顺序。横版等比缩小会把文字一起压小。
2. 以实际栏宽渲染并查看灰度。检查箭头、数值精度、字形、分隔线和文字边界。长度检测为估计，换字体后重看。每段只留一句结论，避免正文、图内标题和图注三处重复。
3. 保留含命名组与活字的 SVG 及输入。交付预览、双语图注、正文引用句和建议位置。去掉或重排字母后，搜索中英文正文和图注中的旧指代。只要求试画时保留已定稿的图。
4. 保留[六图的来源与证据范围](methods.md)。用公开方法演算自构输入时，设 `demo: true`，使图中显示 Synthetic example。复用布局时更新 `source`、标题和每一条记录。公开样例选用已发表方法，避免写入内部路径、实验日志或未发表的图稿。

**竖版引用句**　Figure~\ref{fig:dpr}a compares the passages retrieved by BM25 and DPR.　图~\ref{fig:dpr}a 对比 BM25 与 DPR 检索到的段落。无字母版去掉引用中的 a。

**竖版图注**　For a question about the water between England and Ireland, BM25 retrieves a passage on cycling and DPR retrieves one on the Irish Sea. The bars report DPR retrieval accuracy on the Natural Questions development set (Karpukhin et al., 2020, Tables 7 and 5).

**中文**　对于一道询问英格兰与爱尔兰之间水域的问题，BM25 检索到介绍自行车运动的段落，DPR 检索到介绍爱尔兰海的段落。条形图另列 DPR 在 Natural Questions 开发集上的检索准确率（Karpukhin 等，2020，表 7 和表 5）。

**横版引用句**　Figure~\ref{fig:attention} follows the query for *fly* from dot products to the output vector.　图~\ref{fig:attention} 展示了以 *fly* 为查询时，从点积到输出向量的计算过程。

**横版图注**　A worked example of scaled dot-product attention (Vaswani et al., 2017, Eq. 1). The three rows below the main path show how each token contributes to the output for *fly*. The projected vectors are synthetic.

**中文**　缩放点积注意力演算（Vaswani 等，2017，公式 1）。主流程下方三行分别展示每个词对 *fly* 输出向量的贡献。投影向量为教学构造。
