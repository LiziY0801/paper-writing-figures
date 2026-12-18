"""One unmasked attention head following Vaswani et al. (2017), Eq. 1."""
import math

if __package__:
    from .svg_core import (Canvas, element, need, strings, blend, on_color,
                           INK, GREY, BLUE, TEAL, WHITE, LINE)
else:
    from svg_core import (Canvas, element, need, strings, blend, on_color,
                          INK, GREY, BLUE, TEAL, WHITE, LINE)

ROWS = (74, 117, 160)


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


def _focus(c, d, tokens, i, scores):
    # Equal widths before softmax. A signed logit is not an attention weight.
    c.group("focus")
    c.text(5, 13, "Query for", 17, INK, bold=True)

    paper = d.get("view", "paper") == "paper"
    peak = max(map(abs, scores)) or 1
    for j, token in enumerate(tokens):
        y = ROWS[j]
        c.group(f"key-{j+1}")
        c.path(f"M15 117 C44 117 45 {y} {62 if paper else 70} {y}", BLUE, 2.2)
        c.note(72 if paper else 81, y if paper else y-7, token, 16, INK, width=61)
        if not paper:
            c.text(81, y+11, _vector(d["K"][j]), 14, GREY)
    c.group("query")
    c.dot(15, 117, 6, WHITE, BLUE)
    c.dot(15, 117, 2.7, BLUE)
    c.note(93, 13, tokens[i], 17, TEAL, bold=True, width=119)
    c.text(72 if paper else 5, 40, "Keys" if paper else "q = "+_vector(d["Q"][i]), 15.5, GREY)
    c.group("scaled-scores")
    c.text(228, 40, "Scaled scores", 15.5, GREY, "end")
    if paper:
        c.line(183,54,183,179,GREY,1.15)
        for y, score in zip(ROWS,scores):
            x = 183 + score*39/peak
            c.rect(min(183,x), y-8, abs(x-183), 16, BLUE if score>=0 else blend(BLUE,.45))
            c.g[-1].set("data-score",repr(score))
        c.text(146,204,"−",16,GREY,"middle")
        c.text(183,204,"0",15.5,GREY,"middle")
        c.text(219,204,"+",16,GREY,"middle")
    else:
        for y, score in zip(ROWS, scores):
            c.text(226, y, _fmt(score), 16, INK, "end")
    c.group("scaling")
    if paper:
        c.text(5,204,"q · k / √2",15.5,GREY)
    else:
        c.text(5, 204, "Key vectors", 14, GREY)
        c.text(226, 204, "q · k / √2", 15.5, GREY, "end")


def _weight(w, digits):
    # Every weight in this finite, unmasked example is strictly between 0 and 1.
    text = f"{w:.{digits}f}"
    if float(text) == 0:
        return "<" + f"{10**-digits:.{digits}f}"
    if float(text) == 1:
        return ">" + f"{1-10**-digits:.{digits}f}"
    return text


def _matrix(c, tokens, i, weights, paper=False):
    c.group("attention-matrix")
    c.text(259, 13, "Attention weights", 17, INK, bold=True)
    c.text(595, 13, "Row-wise softmax", 15.5, GREY, "end")
    c.text(320, 40, "Query", 15.5, GREY, "end")
    for j, token in enumerate(tokens):
        c.note(375+89*j, 40, token, 16, INK, "middle", False, width=79)
        c.note(320, ROWS[j], token, 16, TEAL if j == i else GREY, "end", j == i, width=57)
    for j, row in enumerate(weights):
        c.group(f"row-{j+1}")
        for k, w in enumerate(row):
            x, y = 375+89*k, ROWS[j]
            # Every row uses the same linear color ramp over [0, 1].
            color = blend(BLUE, .055 + .945*w)
            c.rect(x-43, y-19.5, 86, 39, color)
            c.g[-1].set("data-weight",repr(w))
            if not paper or j == i:
                c.text(x, y, _weight(w,2 if paper else 3), 17, on_color(color), "middle", j == i)
    c.group("selected-row")
    y = ROWS[i]
    element(c.g, "rect", x=255, y=y-21.5, width=346, height=43, fill="none",
            stroke=TEAL, stroke_width=2.2)
    c.path("M229 55H235V179H229", GREY, 1.3)
    c.arrow(235, y, 253, TEAL)
    c.arrow(602, y, 617, TEAL)
    c.path("M624 55H618V179H624", GREY, 1.3)
    if paper:
        c.group("weight-scale")
        c.text(260,204,"Weight",15.5,GREY)
        c.text(351, 204, "0", 15.5, GREY, "end")
        for k in range(30):
            c.rect(360+6.7*k,199,6.85,10,blend(BLUE,.055+.945*k/29))
        c.text(570, 204, "1", 15.5, GREY)
    else:
        c.text(260, 204, "A = softmax(QKᵀ / √2)", 16, GREY)
        c.text(596, 204, "Keys by column", 14, GREY, "end")


def _arrow(c, p, q, color, width):
    x, y = p
    a, b = q
    length = math.hypot(a-x, b-y)
    if length < 1:
        return
    vx, vy = (a-x)/length, (b-y)/length
    size = min(9, length*.6)
    ex, ey = a-vx*size, b-vy*size
    u, v = -vy*size*.46, vx*size*.46
    c.line(x, y, ex, ey, color, min(width, size*.7))
    element(c.g, "polygon", points=f"{a},{b} {ex+u},{ey+v} {ex-u},{ey-v}", fill=color)


def _values(c, d, tokens, i, weights, output):
    """Preserve a single isotropic scale, including signed and cancelling vectors."""
    c.group("weighted-values")
    paper = d.get("view", "paper") == "paper"
    c.text(632, 13, "Weighted sum", 17, INK, bold=True)
    if d["demo"]:
        c.text(966, 13, "Synthetic example", 15.5, GREY, "end")
    c.note(638, 40, "Values", 15.5, GREY)
    if not paper:
        c.text(966, 40, "Vector addition", 15.5, GREY, "end")
        c.line(632, 189, 966, 189, LINE, 1.1)

    vertices = [(0, 0)]
    for w, row in zip(weights, d["V"]):
        x, y = vertices[-1]
        vertices.append((x+w*row[0], y+w*row[1]))
    vertices[-1] = output
    xs, ys = zip(*vertices)
    scale = min(210/max(max(xs)-min(xs), 1e-12), 104/max(max(ys)-min(ys), 1e-12))
    px = 849 - scale*(min(xs)+max(xs))/2
    py = 115 + scale*(min(ys)+max(ys))/2
    points = [(round(px+x*scale, 4), round(py-y*scale, 4)) for x, y in vertices]
    px, py = points[0]
    end_x, end_y = points[-1]
    c.line(735, py, 965, py, LINE, 1.15)
    c.line(px, 52, px, 178, LINE, 1.15)
    if not paper and abs(px-end_x) > 12 and abs(py-end_y) > 12:
        c.line(px, end_y, end_x, end_y, LINE, 1.1, True)
        c.line(end_x, end_y, end_x, py, LINE, 1.1, True)
    # Endpoint labels only go outside the complete bounding box, never on the path.
    if not paper and abs(px-end_x) >= 80 and abs(py-end_y) >= 34:
        if px < end_x and min(ys) == 0 and min(xs) == 0 and max(ys) == output[1]:
            c.text(px+6, end_y-11, _fmt(output[1]), 14, GREY)
            c.text(end_x, py+12, _fmt(output[0]), 14, GREY, "end" if end_x > 938 else "middle")

    # Token identity follows source order. Direction is also readable in grayscale.
    colors = [TEAL, blend(BLUE,.58), BLUE]
    span = max(abs(v) for row in d["V"] for v in row) or 1
    for j, (token, row, color) in enumerate(zip(tokens, d["V"], colors)):
        c.group(f"value-{j+1}")
        y = ROWS[j]
        if paper:
            c.note(638,y,token,16,GREY,width=59)
            dx,dy=19*row[0]/span,-19*row[1]/span
            a,b=711-dx/2,y-dy/2
            _arrow(c,(a,b),(a+dx,b+dy),color,3.6)
            c.dot(a,b,1.85,color)
        else:
            c.line(631,y-7,647,y-7,color,4.6)
            c.note(653,y-7,token,16,GREY,width=61)
            c.text(653,y+11,_vector(row),14,GREY)
        _arrow(c, points[j], points[j+1], color, 4.5)
    c.group("context-vectors")
    _arrow(c, points[0], points[-1], INK, 2.0)
    c.dot(*points[0], 3.5, INK)
    c.dot(*points[-1], 3.0, WHITE, INK)
    if paper:
        c.arrow(772,204,805,INK)
        c.note(817,204,"Output for "+tokens[i],16,INK,width=149)
    else:
        c.note(632, 204, "Output for "+tokens[i], 16, INK, bold=True, width=158)
        c.text(966, 204, "[" + ", ".join(map(_fmt, output)) + "]", 18, TEAL, "end", True)


def attention(d) -> Canvas:
    tokens, i, _, scores, weights, outputs = _compute(d)
    if d.get("view") == "focus":
        if __package__:
            from .focus import attention_rows
        else:
            from focus import attention_rows
        return attention_rows(d, tokens, i, scores[i], weights[i], outputs[i], _weight)
    c = Canvas(d, 217, heading=False)
    _focus(c, d, tokens, i, scores[i])
    _matrix(c, tokens, i, weights, paper=d.get("view", "paper") == "paper")
    _values(c, d, tokens, i, weights[i], outputs[i])
    return c
