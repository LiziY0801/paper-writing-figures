# 从读者问题到可编辑插图

## 规划

先写一句能由图直接回答的问题，再写图中每个元素来自哪个记录、实现或公式。考虑放在哪一段、单栏或通栏、删掉会损失什么信息。需要选方案时给出两种**结构不同**的构图，保持数据相同。作者已经指定方案并要求绘制时，直接制作和检查。

要找先例时，读[图例库说明](atlas.md)或在技能目录用 `python scripts/find_figures.py --style H --limit 3` 选出相关原图。把原图的阅读顺序、跨栏对齐方式、颜色和连线各自表达什么写清楚，再按新任务画。F、H、I 是读图任务，版式可以另选。

## 竖版案例与紧凑横版

- 读者需要复述一次选择时，先看[单栏案例图](layouts.md)。用短任务、关键原文、并列选择和结果讲清这一步。结尾可以是同一组样本的累计覆盖，也可以是有记录的后续事件。
- 读者需要复述计算过程时，先看[紧凑横版 I](layouts.md)。主路径和原始信息的旁路共享横向空间。下方两处具体展开分别回答信息从哪来、在哪里改变结果。
- 若一张图同时需要讲计算和个案，保留横版做方法总图，竖版只展开改变结果的那一步。先判断同一个案例是否值得在两处重复。

## 生成本地 SVG

在含 `SKILL.md` 的目录运行以下命令，或改用脚本和输入的绝对路径。输出请放在项目工作目录。Python 3.9+，使用标准库。目标文件存在时默认拒绝覆盖，确认属于本次输出才用 `--force`。

```bash
python scripts/draw.py assets/F.json out/F.svg
python scripts/draw.py assets/H.json out/H.svg
python scripts/draw.py assets/I.json out/I.svg
python scripts/draw.py assets/case.json out/case.svg
python scripts/draw.py assets/case-trace.json out/case-trace.svg
python scripts/draw.py assets/I-compact.json out/I-compact.svg
```

复制对应 JSON 后编辑。`title` 是读图问题，`context` 是实验或场景，`demo: true` 在图上注明 Synthetic example。使用自己的数据并核实每个字段后再设为 false。改掉所有演示用的标题、分组和单位。脚本会拒绝一部分过长标签，字体检查是估算值，导出后仍需看实际渲染。只想预览布局时可保留演示标志并明确指出缺失数据。

### F　从总体定位一个案例

[输入示例](../assets/F.json)　适合引言和误差分析。读者先看到问题的规模，再看到一次具体决策。准备总体数 `population`、筛选后分母 `subset`、子集中满足条件的 `cases`，要求 0 < cases ≤ subset ≤ population。按相同单位核对两层分母。屏幕上的连线从选中类别引出。小规模用一单位一点，超过 100 个单位换成占比条。点的顺序没有时间含义。

- `subset_label` 与 `unit` 对应筛选条件和总体单位。`hit_label` 命名选中的一组，`other_label` 准确命名余项。未知或未核验不能写成失败。
- `example_label`、`example` 写一个可定位到该组的案例。`branches` 是两组三元组，分别表示分支名称、观察和结果。实际记录、重放、假设要分开标记。两次独立实验若不能共享起点，换成两幅有独立来源的图。
- 图注交代样本来自哪里，选中子集如何定义。这个模板只展示一个方向的案例。若要解释净收益，再给另一方向的损失量。

### H　追踪名次变化

[输入示例](../assets/H.json)　用同一行数据记录同一对象在两种排序中的分数。`entries` 每行含唯一 `id`、可辨认的 `label`、数字 `before` 和 `after`，`focus` 是强调对象的 ID。顶层 `before` 和 `after` 是两阶段名称，`item` 标识排名对象，`score_label` 说明分数或单位。

- 先用稳定 ID 对齐两侧记录。严禁把两份各自排序后的第 i 行直接拼在一起。模板按分数从大到小排序，支持 2 到 8 个对象，拒绝并列。只提供名次、低分优先或有平局时，先按实际比较规则调整布局。缺失、新增或合并对象要显式表示，只有边际分布时不能连线。
- 线条表示身份对应，粗细用于强调。示例中绿色项目从第三升至第一，原第一名变成第二。实际动作、标注正确性与最终结果是三个不同字段，只有存在证据时才把它们附到右侧。
- 需要画分数修正时，先用原始精度验证原值与改变量能重建新值。不要把两套独立分数误画成可加的分量。

### I　沿主路径展开计算

[输入示例](../assets/I.json)　模板画输入分成两路、汇合后得到输出的结构。`input`、两条 `paths`、`merge` 和 `output` 分别用一对短标签写模块与作用。`insets` 顺序展开下路 `lower` 和汇合点 `merge`，包含标题 `title`、一对 `steps` 和一句简短的 `note`。

- 先按代码走一次输入到输出，记录产生中间量的位置，再把有向边接到实际使用位置。虚线引线只表示放大解释。更新箭头和张量传递需用有方向的边区分。存在额外调用、共享权重、缓存或训练专用标签时，写出具体来源和使用阶段。
- 若实际方法是单链、回路或多路搜索，调整 `pipeline()` 或另绘矢量结构。不要为适配双分支模板虚构第二路。要区分训练和部署时，把监督信号与损失留在训练区，只连到真正更新的模块。

## 出图与验收

白底、无阴影。新版单栏案例和紧凑横版优先用[松绿、梅紫与石墨灰](layouts.md)。原版 F、H、I 可沿用墨色 `#222A31`、石墨灰 `#424E59`、雾蓝 `#8DACC6` 和深蓝 `#385F80`。候选追踪可用青绿与暖棕，加上位置、线型或文字作为第二种标识。图内用英文短标签，少量加粗，颜色的含义跨面板固定。近似同宽的面板对齐边界、标题基线和间距。避免大色块、复杂公式和装饰性箭头。

1. 检查真实版心。单栏案例模板宽 234 PDF 点，通栏模板宽 486 点，默认字号约 7–10 点。直接将通栏图缩成单栏会使字号减半。重新安排证据顺序、减少标签或保留通栏。数字图用实际记录生成，并从记录重算分母、差值和不确定性。
2. 查看 SVG，按最终宽度检查文字、交叉线、端点、公式符号和灰度。长标签宁可缩短或移入图注。保留命名组和活字。PPT 需求使用原生可编辑形状与文本，检查重新排版。
3. 如有 Inkscape，可用下列命令导出。工程已支持 SVG 时可沿用既有流程。导出 PDF 后检查是否嵌入预期字体、是否仍是矢量，PNG 仅用于预览。没有导出工具就明确说明目前能提供的格式。

```bash
inkscape out/F.svg --export-filename=out/F.pdf
inkscape out/F.svg --export-filename=out/F.png --export-width=1800
```

4. 双语图注首句概括比较，再定义对象、分母、证据类型、线型与不确定性。正文点明读者要看什么。面板顺序变化时检查中英引用。若使用 LaTeX PDF 路径，将 `\label` 放在 `\caption` 后，按模板选 `figure` 或 `figure*`。

**虚构示例 F 的引用句**　Figure~\ref{fig:query-example}b shows how a catalog synonym retrieves the book drop guide for a query about returning books after closing.

**英文图注**　Of 50 queries, 20 initially missed the target at rank one. Expansion recovered seven of those 20. One reader’s query illustrates the change. Dots represent queries and are grouped by outcome.

**中文图注**　50 条查询中，20 条原先未在首位命中目标。扩展查询后，这 20 条中有 7 条首位命中。右侧以一条读者查询展示变化。每个点代表一条查询，按结果分组。
