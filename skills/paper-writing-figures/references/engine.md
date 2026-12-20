# 绘图、换数据与校样

在含 `SKILL.md` 的目录运行，或从项目目录传入脚本和数据的绝对路径。复制 JSON 后再改。定稿时保存 JSON、生成脚本、图稿和原始表的位置。正文图见[样图库](figure-review.md)，六种案例和流程图的输入见[绘图指南](figures.md)。

## 方法架构图

多模态编码、模块分支与训练路径按[方法图指南](method-diagrams.md)核对。示例可独立导出带连接端点的 [PowerPoint 方法图](powerpoint.md)、Draw.io 文件和矢量 SVG。

## 直接生成

```bash
python scripts/draw.py assets/I-compact.json out/attention.svg --palette graphite
python scripts/draw.py assets/case.json out/retrieval.svg --proof --final-width-pt 218.27
python scripts/draw.py assets/plots/interval.json out/interval.svg --proof
python scripts/draw.py assets/plots/rate.json out/rate.svg
python scripts/draw.py assets/plots/rate-pair.json out/breakdown.svg --proof
python scripts/draw.py assets/plots/rate-pair.json checks/breakdown.svg --view audit --proof
```

- 六张示例及通用 SVG 模板只需 Python 3.9+。图中保留文字与可编辑图元。图稿按实际内容定高，竖版宽 234 pt、横版宽 486 pt。若版心不同，要按最终缩放比例重查字号。
- `style: plot` 使用 Matplotlib 3.6+，按需在项目环境运行 `python -m pip install "matplotlib>=3.6"`。英文示例优先使用 Arial 或 DejaVu Sans。中文标签需先在绘图环境和阅读器中配置相应字体并查看输出。
- `--proof` 另需 Node.js 18+、可解析的 Node 版 Playwright 和本地 Chromium。可在独立目录运行 `npm install playwright` 和 `npx playwright install chromium`，将 `NODE_PATH` 指向该目录的 `node_modules`。脚本也尝试读取本机 Codex 运行环境的 Playwright。自选浏览器可用 `CHROME_PATH` 指定可执行文件。输出阶段禁用远程请求。浏览器不可用时，去掉 `--proof` 可只画 SVG。
- 全部输出默认拒绝覆盖。显式 `--force` 会替换目标文件，配合 `--proof` 会替换整组同名校样。拒绝重复 JSON 键。

## 先定读图任务

默认 `view: paper`。需要复算时用相同输入另存 `--view audit`。命令行优先于 JSON。切换视图保留原始数据和核对逻辑。六张示例和三种统计图提供两种视图，其他通用模板沿用用户指定的内容。

| 内容 | 正文展示 | 另存核数版 |
|---|---|---|
| 方法与排序 | 保留计算路线、选中对象和必要刻度。CLIP 用零线上下的短条编码向量，仅标最高分。自注意力标出选中行，RRF 输入榜演示只追踪名次变化 | 向量分量、每行分数、权重、小计和算式 |
| 案例 | 保留导致两种选择不同的证据。DPR 不附另一批问题的统计，账单只展示小费分歧。铁丝图保留单位转换 | 独立数据集的检索率、逐笔金额、逐个刻度 |
| 实验结果 | 比较几何位置、幅度、区间和阈值。直接标出的数字应能改变读者的判断 | 按组逐行查阅计数、分母、估计和百分比 |

正文解释最重要的差异，图注给比较方向、总体和必要条件。若需要跨系统精确查值，另用表。图中已有刻度的数值通常无需逐项重写。合成数据保留标识。只有一个样本且没有群体数据时，正文 DPR 可省略 `rates`，需要该组统计的核数版会提示补充。

## 可选混合字体

默认使用 `standard`。作者希望在案例、动机或机制图中区分实例与技术标注时，选择 `--typography mixed`，也可在 JSON 中设置 `"typography": "mixed"`。命令行优先。单独切换字体保留原图的字号、位置、数据和配色。统计图沿用原字体。

- 用手写体标出简短提示语、词元、预测类别或读图提示。用原来的字重强调关键对象。模块标题、算子、公式、分数、刻度和单位保留常规字形。长段引文和代码沿用原字体。
- 新写 SVG 模板时，用 `Canvas.note(...)` 指定可切换的短标注。其余内容用 `Canvas.text(...)`。混合版给手写文字加上 `data-role="annotation"`，便于在 SVG 中选择和编辑。避免对所有文字做全局替换。
- 英文标注优先选 Comic Sans MS，缺失时尝试 Comic Neue、Chalkboard SE、Segoe Print 等本地字体，最后回退到无衬线体。仓库不分发字体。中文标签请检查实际字形。跨设备交付前查看 PDF 内嵌字体，按栏宽核对间距、负号、上下标和灰度。手写标注拥挤时先缩短措辞或改回 `standard`。
- `--view focus` 只适用于这两种计算。它和字体开关互相独立。[CLIP](../assets/mixed/clip.svg) 让每个类别与其余弦分数对齐。[自注意力](../assets/mixed/attention.svg) 只展开 `focus` 指定的一个查询，每行对齐一个键、分数、权重和值向量。完整矩阵可用 `--view paper`。两张演示沿用原合成输入和计算逻辑。

在技能目录中复现，第三条命令用于同版式字体对照。

```bash
python scripts/draw.py assets/I.json out/clip-mixed.svg --view focus --typography mixed
python scripts/draw.py assets/I-compact.json out/attention-mixed.svg --view focus --typography mixed
python scripts/draw.py assets/I-compact.json out/attention-standard.svg --view focus --typography standard
```

## 先定角色，再换颜色

JSON 的 `palette` 可被命令行 `--palette` 覆盖。更换配色时保持同一案例的顺序、计算、字体和几何尺寸。保留箭头、文字、符号或形状帮助读者在灰度下区分结果。

| 选项 | 主色与强调色 | 适合的比较 |
|---|---|---|
| `pine`（默认） | 雾蓝与松绿 | 计算过程、选中对象 |
| `graphite` | 石墨灰与蓝 | 置信区间、比例和低彩度正文图 |
| `navy` | 藏蓝与暖橙 | 两个排序或选中路径 |
| `plum` | 灰紫与松绿 | 决策与证据 |
| `violet` | 灰蓝与紫 | 中间表示与汇合 |

## 数据图

先验证统计单位和分母。把标题、比较方向、区间算法和图注写清楚。各示例均为虚构数据。实测图设 `demo: false`，填写 `source` 与 `context`，核查 SVG 描述中没有私有路径。提供的文字说明由作者核实。脚本不从图注或文件名推断结论。

- [差值与区间](../assets/plots/interval.json)使用 `estimate, low, high, n`。使用同一单位，明确被减数、减数和正方向。采用对称横轴和零线，缩进的空心点表示 `subgroup: true`。区间上下限由分析脚本提供，图形引擎不估计区间。配对二元结果可先看[配对分析](paired.md)。
- [分组比例](../assets/plots/rate.json)使用整数 `count, n`。按 0–100% 轴比较分组。无样本显示 N/A，有样本而无事件显示 0%，核数版显示 0.00%。可用 `percent` 与重算值核对，容许两位小数的舍入。互斥且穷尽各类时才设 `partition: true`，此时检查总数和共同分母。类别互斥性要回到原始记录核实。
- [双面板](../assets/plots/rate-pair.json)适合左图按组求发生率、右图按类型拆解已发生的事件。左侧 `rows` 的各组必须互斥，右侧 `breakdown` 的共同分母等于左侧事件总数。小计 `subtotal.members` 按标签取数，`subtotal.label` 用于显示。正文版左侧为分组柱图，右侧为构成条形图。两边从零起，各自采用百分比刻度，`axis_labels` 可指定两个横轴名称。所选类别连续且至少有两项时画括号标合计。核数版两边的细条均以 100% 为全长。可指定 `boundary_before` 在某组前画虚线，并在图注中解释边界。两侧的组数互相独立，左侧支持 1–16 组，右侧 2–16 类，小计取非空真子集。根据实测标签宽度给左右面板分配空间，必要时改成上下排列。
- 单张统计图支持 1–16 行，`width_pt` 可设 218–540，单位为 PDF 点。标签挤进绘图区会报错。优先缩短或拆分，复查最终字号。比例使用整数计数核对端点。真正的零和满值才显示 0% 或 100%，小于 0.01% 和超过 99.99% 的中间值用不等号标明，保留原始计数。

## 迁移旧输入

[检索图](../assets/case.json)需给出 `answer`、每条摘录对应的布尔值 `hit` 和总体统计的 `rates.method`。按完整短语核对摘录，忽略英文大小写。需同义词判断、语义核实或多答案时，应另作标注并调整核对逻辑。单例和群体结果独立。[购物小票](../assets/case-trace.json)按模型名提供 `tip_included`。[铁丝例题](../assets/F.json)提供 `reviewed_model`、`wire_operations` 和 `missedStep`。旧字段不足时回查记录，切勿按原行序猜测成败。

## 校样验收

`--proof` 输出 SVG、PDF、彩色 PNG、灰度 `.gray.png` 和 `.qa.json`。原生图稿宽度由 JSON 或绘制函数决定。`--final-width-pt` 只改变校样的放置尺寸，保留可编辑 SVG 的原始宽度。使用目标模板中的实际宽度。换算成 PDF 点时，毫米数乘 72 再除 25.4。若从 LaTeX 日志读取 TeX pt，先乘 72/72.27。示例中的 77 mm 和 160 mm 分别对应 218.27 和 453.54 PDF 点。统计图可直接设置 `width_pt` 重排。

1. 浏览器在目标宽度检查文字与画布、其他文字以及线、箭头、路径、矩形的交叠和局部对比度。约 7 pt 是校样提醒阈值，目标期刊和具体印刷条件可能另有要求。
2. 安装 `PyMuPDF>=1.24.3` 时独立读取导出的 PDF，检查页数、尺寸、活字、最小字号、字符缺失、嵌入位图、越界和文字与水平或垂直实线的交叠。浏览器输出的页面尺寸有取整误差。查看 `pdf.status`，只有 `checked` 才实际执行过此项，`skipped` 表示缺少依赖。警告合并到 `warnings`，仍可打开文件定位。
3. 查看灰度版的正负、选中项和缺失操作。查看嵌入论文后的 PDF，核对最终缩放、图注、引用与分页。脚本只检查独立图稿。曲线、细小线端、复杂遮罩、字形替换和科学含义仍需人工核对。警告为空不保证发表质量。
4. 标签拥挤时先调整容器、移动注释或将并排改为上下布局，最后才考虑改变字号。更改数据、宽度或字体后重跑校样。将公开示例与项目图分目录保存。
