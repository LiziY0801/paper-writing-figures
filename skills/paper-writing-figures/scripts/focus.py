"""Aligned CLIP and self-attention rows. The standard and mixed variants share all geometry."""
import math

if __package__:
    from .svg_core import Canvas, WHITE, blend, element, INK, GREY, BLUE, TEAL, RUST, PALE, GREEN, LINE
else:
    from svg_core import Canvas, WHITE, blend, element, INK, GREY, BLUE, TEAL, RUST, PALE, GREEN, LINE

LIGHT = blend(BLUE, 0.46)
RULE = LINE
CLAY = blend(RUST, 0.75)
MINT = GREEN


def head(c, x, y, label):
    c.text(x, y, label, 17, INK, bold=True)


def arrow(c, p, q, color=GREY, weight=1.7, size=7):
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy)
    if length < 0.2:
        return
    ux, uy = dx / length, dy / length
    size = min(size, length * 0.52)
    x, y = q[0] - ux * size, q[1] - uy * size
    w = size * 0.46
    c.line(*p, x + ux * 0.6, y + uy * 0.6, color, min(weight, size * 0.68))
    element(c.g, "polygon", points=f"{q[0]},{q[1]} {x+uy*w},{y-ux*w} {x-uy*w},{y+ux*w}", fill=color)


def outline(c, x, y, w, h, fill=WHITE, color=LIGHT, weight=1.15, r=0):
    return element(
        c.g, "rect", x=x, y=y, width=w, height=h, fill=fill, stroke=color, stroke_width=weight, rx=r
    )


def boat(c):
    """Quiet coastal landscape. Every shape is an editable vector."""
    c.group("sailboat")

    def shape(d, fill):
        element(c.g, "path", d=d, fill=fill)

    c.rect(7, 31, 163, 69, "#E0EDF2")
    c.dot(141, 47, 10, "#EAB67D")
    shape("M7 66L23 59 31 61 53 54 89 65 114 59 132 63 160 55 170 58V74H7Z", "#B9CED2")
    shape("M7 56L32 64 48 62 72 68 121 69 151 61 170 62V77H7Z", "#789AA5")
    shape("M7 62L35 69 93 72 147 68 170 64V80H7Z", "#477182")
    c.rect(7, 72, 163, 28, "#8CB8C5")
    shape("M7 78 Q39 74 75 78 T170 76V100H7Z", "#5B92AA")
    shape("M7 94 Q29 88 70 93 T170 88V100H7Z", "#356680")
    for x, y, l in [
        (11, 76, 16),
        (21, 80, 14),
        (9, 87, 39),
        (29, 92, 19),
        (56, 94, 37),
        (110, 94, 15),
        (135, 80, 18),
        (123, 76, 35),
        (147, 93, 17),
        (112, 87, 31),
        (93, 97, 19),
        (12, 97, 13),
    ]:
        c.line(x, y, x + l, y, "#CAE1E7", 1.05)
    for x, y in [(22, 46), (38, 41), (43, 51)]:
        c.path(f"M{x} {y}q3 -2.6 6 .7q2 -3.1 5 -2.1", BLUE, 1.25)
    c.line(84, 33, 84, 84, INK, 1.7)
    shape("M85 34H102L85 39Z", "#C8764F")
    shape("M81 39Q72 61 44 76H81Z", WHITE)
    shape("M88 39Q110 56 124 76H88Z", "#FFF7E8")
    shape("M88 39L101 71H121L124 76H88Z", "#DA8E5B")
    shape("M36 80H128L115 87Q84 90 53 87Z", "#193D58")
    c.path("M36 80H128M63 80L68 76H97L101 80M44 89Q65 92 84 90T123 89", WHITE, 1.55)


def embedding(c, values, y, scale):
    # One shared axis per eight-dimensional projected feature vector.
    x0 = 321
    c.line(x0, y, x0 + 204, y, "#93A9B9", 1.1)
    for j, x in enumerate(values):
        left = x0 + 6 + j * 24.5
        h = 12 * (abs(x) / scale)
        if x:
            c.rect(left, y - h if x > 0 else y, 16, h, BLUE if x > 0 else CLAY)
        else:
            c.dot(left + 8, y, 1.8, WHITE, GREY)
        c.g[-1].set("data-component", repr(x))


def clip_rows(d, labels, prompts, scores, win, scale, format_score):
    """Share the image across rows and place each prompt on its score baseline."""
    rows = [d["image"], *d["texts"]]
    c = Canvas(d, 216, heading=False)
    c.group("headings")
    for x, title in [
        (7, "Image and prompts"),
        (196, "Encoders"),
        (321, "Projected features"),
        (634, "Cosine similarity"),
    ]:
        head(c, x, 13, title)
    if d["demo"]:
        c.text(964, 13, "Synthetic example", 15.5, GREY, "end")
    for x, end in [(7, 170), (195, 286), (321, 598), (634, 964)]:
        c.line(x, 26, end, 26, RULE, 1.05)
    boat(c)
    c.g.set("transform", "translate(0,3)")
    c.group("encoders")
    for y, name, half in [(65, "Image", 31), (154, "Text", 51)]:
        element(
            c.g,
            "polygon",
            points=f"197,{y-half} 286,{y-half+10} 286,{y+half-10} 197,{y+half}",
            fill=PALE,
            stroke=BLUE,
            stroke_width=1.35,
            stroke_linejoin="round",
        )
        c.text(240, y - 10, name, 16, INK, "middle", True)
        c.text(240, y + 10, "encoder", 15.5, GREY, "middle")
    c.group("image-projection")
    arrow(c, (173, 65), (193, 65))
    arrow(c, (290, 65), (314, 65))
    embedding(c, rows[0], 65, scale)
    c.note(321, 41, "Shared image vector", 16, BLUE)
    c.note(321, 92, "Text vectors", 16, BLUE)
    # Apply cosine similarity with the same image to every row.
    c.group("shared-image")
    c.path("M532 65H566Q577 65 577 76V113", GREY, 1.6)
    arrow(c, (577, 113), (577, 129))
    c.path("M534 104H540V205H534", GREY, 1.5)
    arrow(c, (540, 154), (555, 154))
    c.dot(577, 154, 19.7, PALE, BLUE)
    c.text(577, 154, "cos", 16, INK, "middle", True)
    arrow(c, (600, 154), (615, 154))
    c.path("M622 104H616V205H622", GREY, 1.5)
    c.group("similarity-axis")
    x0, x1 = 720, 900
    lo = -1 if min(scores) < 0 else 0

    def xpos(v):
        return x0 + (v - lo) * (x1 - x0) / (1 - lo)

    for z in [0, 0.5, 1] if lo == 0 else [-1, 0, 1]:
        xx = xpos(z)
        c.text(xx, 85, f"{z:g}".replace("-", "−"), 15.5, GREY, "middle")
        c.line(xx, 102, xx, 203 if z == 0 else 106, GREY, 1.15)
    c.line(x0, 102, x1, 102, GREY, 1.15)
    c.group("prediction")
    c.note(634, 51, "Top match", 16.5, GREY)
    c.rect(733, 36, 120, 32, MINT, r=2)
    c.note(793, 51, labels[win], 17.5, TEAL, "middle", True, width=112)
    for j, (label, prompt, v, score) in enumerate(zip(labels, prompts, rows[1:], scores)):
        y = 116 + 38 * j
        c.group(f"prompt-{j+1}")
        c.note(7, y, prompt, 15.7, INK, width=166)
        arrow(c, (173, y), (193, y))
        arrow(c, (290, y), (314, y))
        embedding(c, v, y, scale)

        c.group(f"match-{j+1}")
        c.note(635, y, label, 16, INK if j == win else GREY, bold=j == win, width=78)
        x = xpos(score)
        c.rect(min(xpos(0), x), y - 7, abs(x - xpos(0)), 14, TEAL if j == win else LIGHT)
        c.g[-1].set("data-cosine", repr(score))
        if j == win:
            c.text(max(xpos(0), x) + 8, y, format_score(score), 16, TEAL, bold=True)
    return c


def attention_rows(d, tokens, i, logits, weights, output, format_weight):
    """Follow only the selected query from its logits to the weighted sum."""
    V = d["V"]
    span = max(abs(t) for row in V for t in row) or 1
    c = Canvas(d, 194, heading=False)
    c.group("headings")
    for x, title in [
        (7, "Query and keys"),
        (185, "Scaled scores"),
        (416, "Attention weights"),
        (704, "Weighted sum"),
    ]:
        head(c, x, 13, title)
    if d["demo"]:
        c.text(964, 13, "Synthetic example", 15.5, GREY, "end")
    for x, end in [(7, 160), (185, 385), (416, 678), (704, 964)]:
        c.line(x, 26, end, 26, RULE, 1.15)
    # Preserve token identity across the whole calculation.
    rows = [77, 123, 169]
    c.group("query")
    c.note(7, 45, "Query", 16, GREY)
    c.note(108, 45, "Key", 16, GREY)
    for y in rows:
        c.path(f"M57 123 C80 123 74 {y} 101 {y}", BLUE, 1.75)
    outline(c, 3, 106, 54, 34, MINT, TEAL, 1.25, 3)
    c.note(30, 123, tokens[i], 17.5, TEAL, "middle", True, width=49)
    c.group("score-scale")
    amp = max(0.5, math.ceil(2 * max(map(abs, logits))) / 2)
    c.text(190, 45, f"−{amp:g}", 15.5, GREY, "middle")
    c.text(257, 45, "0", 15.5, GREY, "middle")
    c.text(324, 45, f"{amp:g}", 15.5, GREY, "middle")
    c.line(257, 59, 257, 184, GREY, 1.12)
    for x0, x1 in [(190, 324), (433, 559)]:
        c.line(x0, 59, x1, 59, LIGHT, 1.12)
        for x in (x0, x1):
            c.line(x, 59, x, 64, LIGHT, 1.12)

    c.group("normalization")
    c.text(377, 104, "softmax", 15.5, GREY, "middle")
    c.path("M335 68H341V178H335", BLUE, 1.4)
    c.path("M418 68H412V178H418", BLUE, 1.4)
    arrow(c, (344, 123), (407, 123), GREY)
    c.text(433, 45, "0", 15.5, GREY, "middle")
    c.text(559, 45, "1", 15.5, GREY, "middle")
    c.note(659, 45, "Value", 16, GREY, "middle")

    verts = [(0.0, 0.0)]
    for j, (token, logit, a, v, y) in enumerate(zip(tokens, logits, weights, V, rows)):
        c.group(f"term-{j+1}")
        c.note(108, y, token, 17, INK, width=65)
        x = 257 + 67 * logit / amp
        c.rect(min(x, 257), y - 7.25, abs(x - 257), 14.5, BLUE if logit > 0 else blend(BLUE, 0.58))
        c.g[-1].set("data-logit", repr(logit))
        tone = [TEAL, blend(BLUE, 0.54), BLUE][j]
        c.rect(433, y - 7.25, 126, 14.5, PALE)
        c.rect(433, y - 7.25, a * 126, 14.5, tone)
        c.g[-1].set("data-weight", repr(a))
        c.text(572, y, format_weight(a, 2), 16, INK)
        c.text(622, y, "×", 17, GREY, "middle")
        dx, dy = v[0] * 23 / span, -v[1] * 23 / span
        base = 659 - dx / 2, y - dy / 2
        arrow(c, base, (base[0] + dx, base[1] + dy), tone, 3.6, 8.5)
        c.dot(*base, 2.1, tone)
        verts.append((verts[-1][0] + a * v[0], verts[-1][1] + a * v[1]))
    c.group("sum")
    c.path("M688 68 H694 V178 H688", GREY, 1.4)
    arrow(c, (697, 123), (716, 123), GREY)
    verts[-1] = output
    X, Y = zip(*verts)
    s = min(209 / max(max(X) - min(X), 1e-10), 108 / max(max(Y) - min(Y), 1e-10))
    pts = [
        (842 + (x - (max(X) + min(X)) / 2) * s, 122 - (y - (max(Y) + min(Y)) / 2) * s) for x, y in verts
    ]
    ox, oy = pts[0]
    c.line(727, oy, 961, oy, RULE, 1.12)
    c.line(ox, 62, ox, 185, RULE, 1.12)
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        c.group(f"contribution-{j+1}")
        arrow(c, a, b, [TEAL, blend(BLUE, 0.54), BLUE][j], 4.4, 8.6)
    c.group("output")
    arrow(c, pts[0], pts[-1], INK, 2.3, 9)
    c.dot(*pts[0], 3.5, INK)
    c.dot(*pts[-1], 3, WHITE, INK)
    arrow(c, (737, 45), (764, 45), INK, 2.2)
    c.note(777, 45, "Output for " + tokens[i], 16, INK, width=179)
    return c
