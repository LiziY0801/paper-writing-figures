# 单栏案例图与紧凑横版 I

先写读者看完后能复述的一句话。**哪一条证据改变了选择**适合单栏案例。**哪一路信息在哪里改变了输出**适合紧凑横版 I。这里的 ACL 风格是构图参考，具体尺寸与标注以当前稿件和投稿要求为准。

[六张原稿](figure-review.md)保留初始构图。下文命令按 JSON 中的证据重新计算并绘制。原稿和当前样图都可编辑。

## 单栏案例图

用一个例子贯穿全图。先从记录中找出决策前能看到的内容，单独列出事后才知道的结果。按需要保留任务、分歧和证据。账单案例直接呈现遗漏的小费和两种答案。核数版另附小票与累计金额。

1. **任务与分歧**　顶部放一句问题或目标。任务可压缩，日志摘录保留关键原词、否定、编号和条件，截断处标出省略。用一处高亮帮读者找到线索。人物和阅读者图标只标识说话者。将两个候选紧贴证据并排放置，保持对象名称和颜色一致。
2. **决定性一步**　在同一行展示输入、改变选择的操作、输出。也可把同一状态沿实线引向真实执行，沿虚线引向独立回放，旁边直接写明证据类型。模型首选、执行记录、参考答案、离线验证必须准确区分。两条独立轨迹若历史不同，不能画成同一起点的实测分支。
3. **结果与范围**　仅在同一子集的统计直接回答图中问题时，标出筛选条件、总体和分母。每条底轨满宽都对应这个分母，详细计数放在表格或核数版。只有个案时，沿真实时间顺序展示后续观测。单步成功与整项任务完成分别标记。

在含 `SKILL.md` 的目录执行。复制输入到工作目录后替换示例字段。

~~~bash
python scripts/draw.py assets/case.json out/case.svg
python scripts/draw.py assets/case-trace.json out/case-trace.svg
~~~

[DPR](../assets/case.json) 使用 `operator: "dpr"`。填写问题 `task` 和答案短语 `answer`。如需高亮题干，可按出现顺序提供 `water_term` 和两个 `places`。在 `passages` 中给两条记录，各含 `method`、`title`、`excerpt` 和已核验的布尔值 `hit`。脚本逐条检查摘录中是否出现完整答案短语，忽略大小写，判断与 `hit` 不符时停止。涉及别名、否定或多种答案时，先按实际评测规则处理。正文版只展示两条检索证据。核数版需要 `rates`，其中 `rates.method` 指定下方统计对应的方法，必须与上方一个方法同名。用 `case_reference` 和 `rates.scope` 分别注明案例和统计的出处。

[CoT 订单](../assets/case-trace.json) 使用 `operator: "bill"`，由 `groceries`、`service_pct`、`delivery` 和 `tip` 重构金额。`models` 决定展示顺序，`tip_included` 按模型名记录是否计入小费。正文版比较是否计入小费和最终总额，核数版展开每一步。该模板仅适用于其他收费步骤一致、各项均为整美元的例子。

下表是通用竖版 `style: "case"` 的字段，省略 `operator` 或设为 `generic`。

| 数据 | 写法 |
|---|---|
| 任务与证据 | 用 `task_label`、`task`、`evidence_label` 定位场景。`excerpts` 是 2–4 对短标签与证据。 |
| 选择及解释 | `choices` 两对标签和候选，`mechanism_label` 下的 `steps` 接受 1–4 项，`feedback` 是可核对的结果。`captions` 按段给出三行说明。 |
| 语义颜色 | `evidence_roles`、`choice_roles`、`step_roles`、`event_roles` 是和相应列表等长的可选数组。使用 `neutral`、`positive`、`negative`。未指定时保持中性，步骤在末尾不代表正确。 |
| `rates` | 论文只公布百分比时用 `label` 和 `scope` 标明评测集、范围和设置。`top_k` 填 2–5 对 `[k, 百分比]`，k 严格递增，百分比在 0–100 之间且不减。整条底轨表示 100%。DPR 案例取自表 7，统计另取表 5。保留公布精度，不从四舍五入的百分比反推人数。 |
| `coverage` | 填 `population`、`unit`、`subset_label`、`subset`。用 `top_k` 给 2–5 个 `[k, 累计命中数]`。同一组样本按固定排序截取前 k 项，k 递增，计数不减且不大于分母。不同设置下独立重排的点应另绘。 |
| `trace` | 填 `label` 和 2–5 对 `[步骤, 实际观测]` 构成的 `events`。`rates`、`coverage`、`trace` 三者只选一个。没有可核验的末段时，删掉该段并重新排版。 |
| 版式 | `letters` 默认 true，正文要分别回指时用 (a)(b)(c)。设 false 保留分段说明。无角色场景可将 `icons` 设 false，释放左右空间。 |

如果只知道排序和分数，可以用 [H](figures.md) 跟踪相同 ID。要把评分变化放进一张竖版实例，保留原首选和新首选两条，注明展示范围。先按未舍入分数核对运算，再展示修正和新分。其他候选由补表承载。

## 紧凑横版 I

主行只讲一次完整计算。左侧放输入和已存在的计算，中间画改变结果的几个操作，右侧放汇合与输出。若原始信息直接参与汇合，可让它从主线上方经过。用细石墨灰线表达这条旁路，新增路径用松绿。把箭头接到信息真正被使用的位置。

- **画出操作。** 原始分数与修正相加才画加号。按 ID 合并并取高分就标 max。同一算子出现两次要交代是否共享。对有界函数可用真实曲线和上下界，网络节点数若仅为示意，在图注给出真实维度或注明示意。
- **区分操作前后的量。** 自注意力图左侧用等宽线连接查询与键，零线两侧的短条表示缩放点积。中间矩阵用统一色阶表示逐行 softmax 后的权重，轮廓圈出选中行。右侧短箭头展示每个值向量的方向，旁边使用独立的统一尺度把加权后的向量首尾相接，深色合向量表示输出。
- **按实现换结构。** 复用的是布局逻辑。若方法没有旁路、训练区、神经网络或第二次调用，直接改掉相应图元。方法图默认使用局部短标签，整图标题留给论文图注。正文需分别引用时再给局部加字母。

~~~bash
python scripts/draw.py assets/I-compact.json out/I-compact.svg
~~~

[自注意力输入](../assets/I-compact.json) 使用 `operator: "attention"`。[绘图程序](../scripts/attention.py) 按[原文公式 1](methods.md)计算单个无掩码注意力头，示例矩阵为自构数据。`tokens` 填三个不同的短词，`focus` 是从 0 开始的查询行。每个 `Q`、`K`、`V` 矩阵含三行，每行两个 −9 至 9 的整数。这里的尺寸和取值范围方便排版。矩阵按词序排列，点积除以 √2 后逐行做 softmax。计算加权和时使用完整精度。正文只标出选中行的权重，核数版展开各行，显示三位小数。有限无掩码权重若舍入后等于 0 或 1，则以不等号表示。

[双路检索](../scripts/compact_pipeline.py) 可用 `operator: "lookup"` 或省略算子。`query` 为 4 个词，`match` 取其中连续 2 个，`synonym` 为追加的 2 个词，`index` 为共享索引名。`entries` 含 4 个唯一的文档 ID 和标签。两路分数 `original`、`expanded` 均在 0–1 之间，最多两位小数。按 ID 取较高值，原始和合并后的排名各自不能有并列。

## 配色、密度和交付

| 用途 | 起始设置 |
|---|---|
| 纸面与正文 | 白底、深色短标签。保留一个醒目的对比，辅助说明降为常规字重。 |
| 对象与结果 | 采用[与任务相符的配色](figure-review.md)，同一对象跨区域可追踪。加上位置、线型或文字等第二种提示。 |
| 试排 | 样图单栏宽 234 pt，通栏宽 486 pt。高度由内容决定。主标签约 7–9 pt，线约 0.5–0.8 pt。SVG 中 2 个坐标单位对应 1 PDF 点。 |

1. 先删重复标题、无意义图标和等高空框。缩短绕行的箭头，保留用于展示分歧、缺项、名次或真实尺度的空间。重排到单栏时按案例重写阅读顺序。横版等比缩小会把文字一起压小。
2. 以实际栏宽渲染并查看灰度。检查箭头、数值精度、字形、分隔线和文字边界。长度检测为估计，换字体后重看。每段只留一句结论，避免正文、图内标题和图注三处重复。
3. 保留含命名组与活字的 SVG 及输入。交付预览、双语图注、正文引用句和建议位置。去掉或重排字母后，搜索中英文正文和图注中的旧指代。只要求试画时保留已定稿的图。
4. 保留[六图的来源与证据范围](methods.md)。用公开方法演算自构输入时，设 `demo: true`，使图中显示 Synthetic example。复用布局时更新 `source`、标题和每一条记录。公开样例选用已发表方法，避免写入内部路径、实验日志或未发表的图稿。

**竖版引用句**　Figure~\ref{fig:dpr} compares the passages retrieved by BM25 and DPR.　图~\ref{fig:dpr} 对比 BM25 与 DPR 检索到的段落。

**竖版图注**　For a question about the water between England and Ireland, BM25 retrieves a passage on cycling and DPR retrieves one on the Irish Sea. The passages are abridged from Karpukhin et al. (2020, Table 7).

**中文**　对于一道询问英格兰与爱尔兰之间水域的问题，BM25 检索到介绍自行车运动的段落，DPR 检索到介绍爱尔兰海的段落。段落节选自 Karpukhin 等（2020，表 7）。

**横版引用句**　Figure~\ref{fig:attention} follows the query for *fly* from dot products to the output vector.　图~\ref{fig:attention} 展示了以 *fly* 为查询时，从点积到输出向量的计算过程。

**横版图注**　A worked example of scaled dot-product attention (Vaswani et al., 2017, Eq. 1). The outlined row gives the weights for *fly*. The arrows at right show how the weighted value vectors sum to the output. The projected vectors are synthetic.

**中文**　缩放点积注意力演算（Vaswani 等，2017，公式 1）。框选行给出查询词 *fly* 的权重，右侧箭头展示加权后的值向量怎样相加得到输出。投影向量为教学构造。
