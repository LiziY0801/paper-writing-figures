"""One unmasked attention head following Vaswani et al. (2017), Eq. 1."""
import math

if __package__:
    from .svg_core import Canvas, element, need, strings
else:
    from svg_core import Canvas, element, need, strings


INK, GREY, RULE = "#26272B", "#525259", "#BBC5C8"
PINE, LIGHT, PLUM, WHITE = "#006761", "#E7F2EF", "#784061", "#FFFFFF"
SERIF = "Times New Roman, Times, serif"


def _dot(x, y):
    return math.fsum(a*b for a, b in zip(x, y))


def _compute(d):
    need(d["style"] == "I-compact" and d["operator"] == "attention",
         "Use I-compact with operator attention")
    tokens = strings(d["tokens"], 3)
    need(len(set(tokens)) == 3, "Use three distinct token labels to identify the rows")
    i = d["focus"]
    need(type(i) is int and 0 <= i < 3, "focus must be a zero-based row index from 0 to 2")
    for name in ("Q", "K", "V"):
        matrix = d[name]
        need(isinstance(matrix, list) and len(matrix) == 3 and
             all(isinstance(row, list) and len(row) == 2 for row in matrix),
             f"{name} must have three rows and two columns")
        need(all(type(v) in (int, float) and -9 <= v <= 9 and int(v) == v
                 for row in matrix for v in row),
             f"Use single-digit integers from -9 to 9 for the compact {name} matrix")
    scale = math.sqrt(len(d["K"][0]))
    dots = [[_dot(q, k) for k in d["K"]] for q in d["Q"]]
    logits = [[s/scale for s in row] for row in dots]
    weights, outputs = [], []
    for row in logits:
        exps = [math.exp(v-max(row)) for v in row]
        denom = math.fsum(exps)
        weights.append([v/denom for v in exps])
        outputs.append([_dot(weights[-1], col) for col in zip(*d["V"])])
    return tokens, i, dots, logits, weights, outputs


def _fmt(v):
    return ("0.000" if abs(v) < .0005 else f"{v:.3f}").replace("-", "−")


def _vector(row):
    return "[" + ", ".join(str(int(v)).replace("-", "−") for v in row) + "]"


def _operator(c, x, y):
    c.dot(x, y, 12, WHITE, INK)
    for j in (1, -1):
        c.line(x-5, y-5*j, x+5, y+5*j, INK, 1.9)


def _tile_color(value, norm):
    target = (0, 103, 97) if value >= 0 else (120, 64, 97)
    ratio = abs(value)/norm if norm else 0
    return "#" + "".join(f"{round(238+(v-238)*ratio):02x}" for v in target)


def _grid(c, x, matrix, focus, norm, width=24):
    for i, row in enumerate(matrix):
        for j, v in enumerate(row):
            c.rect(x+j*width, 49+16*i, width-2, 14, _tile_color(v, norm))
    element(c.g, "rect", x=x-2, y=47+focus*16, width=len(matrix[0])*width+2, height=18,
            stroke=INK, stroke_width=1.35, fill="none")


def _flow(c, d, tokens, focus, scores, weights, outputs):
    c.group("shared-sequence")
    c.text(37, 12, "Sequence", 14, INK, "middle", True)
    for j, token in enumerate(tokens):
        y = 40+j*29
        c.rect(4, y-11, 67, 22, LIGHT if j == focus else WHITE, PINE if j == focus else RULE)
        c.text(37.5, y, token, 14, PINE if j == focus else GREY, "middle", j == focus, width=60)
    c.line(71, 69, 91, 69, GREY)
    c.line(91, 19, 91, 95, GREY)
    c.dot(91, 69, 2.6, GREY)
    for name, y in (("V", 19), ("K", 57), ("Q", 95)):
        c.group("projection-" + name)
        c.arrow(91, y, 115, GREY)
        c.text(129, y, name, 17, INK, "middle", True, font=SERIF)
        for j, vec in enumerate(d[name]):
            x = 146+59*j
            active = name == "Q" and j == focus
            c.rect(x, y-12, 56, 24, LIGHT if active else WHITE, PINE if active else RULE)
            c.text(x+28, y, _vector(vec), 14, PINE if active else GREY, "middle", active)
    c.group("value-bypass")
    c.line(325, 19, 458, 19, GREY)
    c.text(536, 19, "Value vectors", 14, GREY, "middle", True)
    c.path("M612 19 H768 V50", GREY, 1.5)
    element(c.g, "polygon", points="768,58 764,50 772,50", fill=GREY)
    c.group("query-key-product")
    c.path("M325 57 H347 V46 H372 V58", GREY, 1.4)
    element(c.g, "polygon", points="372,65 368,58 376,58", fill=GREY)
    c.path("M325 95 H341 V78", PINE, 1.5)
    c.arrow(341, 78, 358, PINE)
    _operator(c, 372, 78)
    c.text(372, 109, "QKᵀ", 15, INK, "middle", True)
    c.arrow(387, 78, 438, GREY)
    c.text(412, 59, "÷ √2", 14, INK, "middle")
    c.group("scaled-scores")
    _grid(c, 445, scores, focus, max(abs(v) for row in scores for v in row))
    c.text(480, 110, "Scaled scores", 14, INK, "middle", True)
    c.group("row-softmax")
    c.arrow(523, 72, 636, PINE)
    c.text(580, 55, "Softmax", 14, PINE, "middle", True)
    c.text(580, 88, "by row", 14, GREY, "middle")
    _grid(c, 643, weights, focus, 1)
    c.text(678, 110, "Weights A", 14, PINE, "middle", True)
    c.group("value-product")
    c.arrow(720, 72, 754, PINE)
    _operator(c, 768, 72)
    c.text(768, 110, "AV", 15, INK, "middle", True)
    c.arrow(784, 72, 816, PINE)
    c.group("context-vectors")
    c.text(899, 12, "Output vectors", 14, INK, "middle", True)
    for j, (token, row) in enumerate(zip(tokens, outputs)):
        y = 40+29*j
        col = PINE if j == focus else GREY
        if j == focus:
            c.rect(820, y-12, 149, 24, LIGHT)
        c.text(822, y, token, 14, col, bold=j == focus, width=44)
        c.text(915, y, "[" + ", ".join(map(_fmt, row)) + "]", 14, col, "middle", j == focus)


def _detail(c, d, tokens, i, dots, scores, weights):
    c.group("detail-labels")
    c.line(4, 125, 968, 125, RULE, 1.2)
    c.line(486, 132, 486, 259, RULE, 1.2)
    c.text(4, 142, "Scaled dot-product attention", 17, INK, bold=True, font=SERIF)
    c.text(470, 142, f"Query   {tokens[i]}   {_vector(d['Q'][i])}", 14, PINE, "end", True, width=207)
    c.text(501, 142, "Weighted sum of values", 17, INK, bold=True, font=SERIF)
    if d["demo"]:
        c.text(967, 142, "Synthetic example", 14, GREY, "end")
    for x, name in ((4, "Token"), (501, "Token")):
        c.text(x, 168, name, 14, GREY, bold=True)
    for x, name in ((114, "Key"), (188, "Dot"), (262, "Scaled"), (393, "Weight"),
                    (616, "Value"), (719, "Weight"), (840, "Contribution")):
        c.text(x, 168, name, 14, GREY, "middle", True)
    c.line(4, 180, 471, 180, RULE, 1.1)
    c.line(501, 180, 968, 180, RULE, 1.1)
    for j, (token, key, value, w) in enumerate(zip(tokens, d["K"], d["V"], weights[i])):
        y = 194+25*j
        top = w == max(weights[i])
        col = PINE if top else GREY
        c.group(f"key-{j+1}")
        c.text(4, y, token, 14, col, bold=top, width=70)
        c.text(114, y, _vector(key), 14, INK, "middle")
        c.text(188, y, str(int(dots[i][j])).replace("-", "−"), 14, INK, "middle")
        c.text(262, y, _fmt(scores[i][j]), 14, PLUM if scores[i][j] < 0 else INK, "middle")
        c.rect(314, y-4, 105, 8, "#EDF0F0")
        c.rect(314, y-4, round(105*w, 4), 8, PINE if top else "#80B6AD")
        c.text(470, y, _fmt(w), 14, col, "end", top)
        c.group(f"value-{j+1}")
        c.text(501, y, token, 14, col, bold=top, width=70)
        c.text(616, y, _vector(value), 14, INK, "middle")
        c.text(666, y, "×", 15, GREY, "middle")
        c.text(719, y, _fmt(w), 14, col, "middle", top)
        c.arrow(751, y, 778, GREY)
        c.text(840, y, "[" + ", ".join(_fmt(v*w) for v in value) + "]", 14, col, "middle", top)
    c.group("sum")
    c.path("M903 194 H920 V244 H903", PINE, 1.5)
    c.arrow(920, 219, 944, PINE)
    c.dot(956, 219, 11, LIGHT, PINE)
    c.text(956, 219, "Σ", 16, PINE, "middle", True, font=SERIF)


def attention(d) -> Canvas:
    tokens, i, dots, scores, weights, outputs = _compute(d)
    c = Canvas(d, 264, heading=False)
    _flow(c, d, tokens, i, scores, weights, outputs)
    _detail(c, d, tokens, i, dots, scores, weights)
    return c
