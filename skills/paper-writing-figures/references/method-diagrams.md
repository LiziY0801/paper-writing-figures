# 从方法到可编辑架构图

画这类图之前，先让读者能用一句话说出**哪个输入经过哪一步，改变了哪个输出**。多分支、张量、训练与推理可能被混淆时用本指南。讲清单次决策或名次变化时，优先看[案例与横向流程](layouts.md)。

## 先把计算讲对

1. 选定一份实现或论文章节。逐项读输入、张量轴、参数共享、训练信号和推理返回值。分歧记在工作记录里，未经证实的模块不画进实线主路。
2. 在稿外列出“来源 → 操作 → 去向、阶段、形状、出处”。查清拼接、加法、点积、读写、筛选的区别。分叉表示同一对象被复用，汇合点写清操作。跨线不表示合并。参数冻结、可训练和仅训练使用是不同属性，按实际实现标记。
3. 从最终预测逆向走一遍，找出必经的操作。再从损失逆向走一遍，把额外依赖的标签和辅助头分开。暂时隐藏训练支路，检查输入能否到达输出。涉及循环时，只展开能说明状态变化的两步，并标出跨步传递的量。
4. 选定一个真正值得放大的操作。优先展示一个会被误读的计算，例如注意力中哪个轴归一化、路由中谁选谁、相似度矩阵的行列分别是什么。数字明细和整张结果表保留在正文表格或核对稿。

## 让视觉结构表达计算

- **先排主路。** 用最终栏宽起稿，先放输入和输出，再放中间发生变化的位置。两条可比较的支路用同样的纵向对齐线。把共享步骤放在汇合点之后。只在需要解释边界时使用组框，避免给每个步骤套一层标题栏。
- **对象有形状。** 一条序列用连续词元，一组特征用有序格阵，一组重复模块可用少量偏移叠片。用简洁正面和浅色顶、侧面表现空间张量时，三面共享边，透视方向一致，文字留在正面。叠片示意重复时不要让片数暗示未经核实的层数。色块深浅对应数值时必须能从源数据重算。
- **连线有语义。** 本示例中实心箭头表示前向计算，虚线箭头通向训练目标，浅细无向线仅配对输入。折点只做转向，箭头落在目标边缘。新增条件、控制或梯度路径时单独定义线型，在图例中解码。不要把所有关系都画成从左往右的实线。
- **留白有边界。** 先缩去同一模块内部的空隙，再缩模块间距。保留绕线间隙、图例和短标签的呼吸空间。默认白底，冷灰文字，雾蓝和低饱和青色区分两路。示例采用 Times New Roman，公式与稿件一致。混合手写体只用于确有需要的短注。图中英文，双语图注另排。
- **从参考图借布局。** 对照原图的主路走向、层次与密度，在同一栏宽检查。需要复刻一张给定架构时先数输入、输出、分支和连接，再还原形状与排版。保留学术来源和使用权限记录。未发表课题的内容不得混入公共样图。

## 示例 · CLIP 的配对目标

依据 Radford 等的[论文图 3，第 3 页](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3)重画训练过程。这里用三个自构的图形与名称，提供每路投影之后的六维非负向量。编码器和投影层仅作示意，没有运行预训练模型。浅色叠片表示编码器内部有多层，片数没有数量含义。

![CLIP 训练路径](../assets/method/clip-training.svg)

图像和文本各自逐行做 L2 归一化。设所得矩阵为 U、V，批内得分为 exp(t) U Vᵀ。右侧沿行、列分别计算交叉熵并取平均。脚本计算向量与得分，损失只画计算路径。向量色阶对应归一化分量，得分色阶按 exp(t) 缩放。**第二行第三格比第二格深，方框仍在第二格。** 配对关系由输入顺序给定。这个例子专门检查读者能否分辨最高分与监督目标。

**English caption**

CLIP training on three synthetic image–text pairs. Rows index images and columns index texts. Outlines mark the paired targets even when another text scores higher. Dashed arrows trace the two training losses and their mean.

**中文图注**

以三组合成图文对示意 CLIP 训练。矩阵的行对应图像，列对应文本。方框标出配对目标，即使另一段文本得分更高，目标仍保持不变。虚线箭头表示两个训练损失及其取平均的过程。

## 生成与检查

在综合 Skill 目录运行，使用 Python 3.9+。复制[输入与路径定义](../assets/method/clip-training.json)到自己的工作目录再修改。渲染时自动检查路径。修改带有连接标记的 SVG 后可单独复核。

~~~sh
python scripts/draw.py assets/method/clip-training.json out/train.svg
python scripts/method_graph.py assets/method/clip-training.json out/train.svg
python scripts/method_drawio.py out/train.svg out/train.drawio
python scripts/method_pptx.py out/train.svg out/train.pptx --spec assets/method/clip-training.json
python scripts/draw.py assets/method/clip-training.json out/print.svg --proof --final-width-pt 453.54
~~~

- [SVG](../assets/method/clip-training.svg) 保留英文文本、图元和命名分组。[Draw.io 文件](../assets/method/clip-training.drawio) 保留原生分组、文字和可移动连接。用 diagrams.net 打开副本，移动一个模块，检查连线跟随和折点避让。不同编辑器会替换字体或调整箭头宽度。重新导出后按实际版心复查。手改 Draw.io 不会回写 JSON。
- 需要 [PowerPoint 源文件](../assets/method/clip-training.pptx) 时，按[原生 PPTX 指南](powerpoint.md)生成分组、文本和已绑定的连接符。生成需要 Node.js 和本地可用的 `@oai/artifact-tool`。在副本上移动矩阵并保存重开，确认四个连接点仍分开且跟随矩阵。
- 选用 [PDF 及灰度校样](engine.md) 时，把示例中的 453.54 换成排版后的宽度，单位为 PDF 点。逐条检查端点是否碰到正确对象、灰度下两条支路是否能分辨、是否有缺字、相邻文本和线条是否重叠，最后放回论文检查图注和正文引用。

## 迁移到自己的方法图

这里的 [CLIP 渲染器](../scripts/clip_training.py) 只接受三对符号及六维非负向量，适合验证画法。换模型时，新写该模型的排版和计算。沿用下列接口可独立复用[路径检查](../scripts/method_graph.py)、[Draw.io 导出](../scripts/method_drawio.py)与 [PPTX 导出](../scripts/method_pptx.py)。

1. 在图稿 JSON 中填写 `graph`。先按照代码写出期望路径，避免从成图反推输入。每条路径是有序 ID 数组，可共享子路径。示例如下。
2. 每个节点用一个顶层 `<g id="…">`。一条箭头用一条折线，声明 `data-source`、`data-target`、`data-phase="forward"` 或 `"training"`，以及 `data-arrow="end"`。折线末端取箭头尖端。另画的三角形在同组置于其后，标记 `data-arrow="tip"`。训练箭头使用虚线。
3. 核查每一个模块、方向、终点、训练与前向的连线类型。检查器支持展开后的无环图，仅检查按约定标记的箭头和组名。它无法判断原始定义是否科学正确、未标记的线条含义、实际端点位置或公式是否成立。手动核对这些内容。
4. Draw.io 导出器只接受与此示例相同的平铺 SVG 子集，包括无变换的矩形、圆、文字、直线、折线和标记为箭头尖端的三角形。任意 SVG、嵌套变换、曲线和位图需单独实现。不要为通过导出而静默删掉内容。

~~~json
{
  "graph": {
    "inputs": ["image", "text"],
    "outputs": ["score"],
    "training_inputs": ["label"],
    "training_outputs": ["loss"],
    "forward": [["image", "vision", "score"], ["text", "language", "score"]],
    "training": [["score", "loss"], ["label", "loss"]]
  }
}
~~~

## 可复用指令

> 先读当前课题的方法和代码。列出有出处的前向计算与训练目标，并注明哪些细节尚未确认。用一张紧凑的横向英文架构图呈现最重要的计算。用张量、实际算子和明确的汇合点说明变化，检查去掉训练支路后仍能得到输出。交付可编辑源稿和最终栏宽的彩色、灰度预览。说明哪一处最可能被误读，如何用图形消除歧义。

**设计参考**　[Haohaha-11/draw-in-method](https://github.com/Haohaha-11/draw-in-method) 对科学语义、可编辑模块和连线检查的处理启发了这套工作方式。此处的图稿、代码和说明独立编写，未打包该项目的脚本、素材或提示词。
