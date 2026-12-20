# 把论文方法图交付为原生 PowerPoint

作者要手动调整图中模块、字体、配色或箭头时，保留一份可继续编辑的 PPTX。已经确认的版式沿用原有画布。每张图单独占一页，图注和论文正文仍在 LaTeX 中维护。

[下载 CLIP 示例](../assets/method/clip-training.pptx) · [同版 SVG](../assets/method/clip-training.svg) · [输入与路径表](../assets/method/clip-training.json) · [方法与数据出处](method-diagrams.md)

## 直接使用

打开样图副本即可编辑，无需安装工具。在 PowerPoint 的选择窗格中选中 `image-projection`、`logits` 等命名组，再单击组内文字改标签。拖动整个组可带动箭头。端点是组内名为 `port-…` 的透明小矩形。保留这些端点，尤其是同一侧接两条路径的模块。修改任一分支后，复查箭头指向、虚实线和边界。缩放或大幅改动布局后可能要调整折点。

示例采用 [Radford 等的 CLIP 训练过程](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3)和自构输入。17 个组包括 14 个计算节点和标题、配对线、图例。28 处标签是文本框，14 条箭头是两端绑定的原生连接符。移动 `logits` 时，两入两出应各自跟随。第二行的方框表示已知配对，改色时仍须区分配对目标和最高得分。

## 生成自己的文件

在综合 Skill 目录运行。生成器在本地读取文件，使用 Python 3.9+、Node.js 和可解析的 `@oai/artifact-tool`。已在 2.8.266 版上验证。脚本尝试从 Codex 运行环境查找 Node 和模块，也可用 `RUNTIME_NODE` 指定 Node 可执行文件、`RUNTIME_NODE_MODULES` 或 `NODE_PATH` 指定已有的 `node_modules` 绝对路径。缺少绘图依赖时仍可直接编辑示例，或用标准库生成 SVG 和 Draw.io。

~~~sh
python scripts/method_pptx.py assets/method/clip-training.json out/train.pptx
python scripts/method_pptx.py assets/method/clip-training.svg out/from-svg.pptx --spec assets/method/clip-training.json
~~~

- 直接输入 JSON 时，调用现有 `style=method` 渲染器，并核对 `graph`。目前内置的 JSON 方法图是 `clip-training`。
- 换成其他架构时，按[分组与连接约定](method-diagrams.md)准备方法 SVG。每个模块用顶层命名组，连接符标出源、目标和箭头方向。建议另备独立路径表，用 `--spec` 核对连线和训练分支。省略它时仍检查形状、分组和端点绑定，无法判断是否少画了一条应有的路径。
- 支持单行文本、矩形、圆、水平与垂直线段。箭头支持直线及带一或两个直角转弯的正交折线。两个转弯时首尾方向一致。同一对模块间只画一条同向箭头。多条平行路径要显式区分中间模块。曲线、嵌套变换、位图及任意第三方 SVG 需要重新组织源图。
- 每个 viewBox 单位映射为 1 个 PowerPoint 磅。边长范围为 72 至 4032 单位。按比例保留原图的宽高比，字号取最接近的半磅。文字优先使用 SVG 的第一个字体。未安装该字体时复查替换后的宽度、上下标和换行。SVG 的 `desc` 会进入演讲者备注，公开前核对来源并清理不宜分享的信息。
- 输出默认拒绝覆盖。明确要替换时加 `--force`。请把手工修改的版本另存为新文件，脚本不会把手改内容反向同步到 JSON、SVG 或 Draw.io。

## 验收

1. [导出脚本](../scripts/method_pptx.py)调用[原生绘图模块](../scripts/method_pptx.mjs)，再恢复分组与折点。交付前检查导出的组、文字、两端绑定、箭头、线型和来源备注。遇到不支持的输入时，定位对应对象并改用可编辑图元。
2. 打开最终文件的副本，改一个词，移动一个含多条连线的组，保存并重新打开。确认另一路标签没变，多端口没有合并，箭头与文字没有碰撞。记录实际检查过的软件。只有结构检查时，明确编辑器中的显示和拖动尚未验证。
3. 进论文时从最后确认的编辑稿重新导出矢量文件。把它按目标栏宽排回主稿，核对彩色、灰度、双语图注及交叉引用。若手改了 PPTX，勿沿用过期的 SVG 或 PDF。

维护者可在仓库根目录设置环境变量 `RUN_PPTX_EXPORT=1` 后运行 `python -m unittest discover -s tests -p "*pptx*.py"`，用本地运行环境重建示例和中文竖向图。未设置时跳过需要 Node 的重建用例，仍验证已打包的 PPTX。
