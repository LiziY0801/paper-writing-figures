"""A compact CLIP training example. The projected vectors are illustrative."""
import math

if __package__:
    from .svg_core import Canvas, INK, GREY, LINE, TEAL, BLUE, WHITE, FOG, blend, element, need, label
else:
    from svg_core import Canvas, INK, GREY, LINE, TEAL, BLUE, WHITE, FOG, blend, element, need, label

FACE = "Times New Roman, Liberation Serif, serif"
GLYPHS = {"ring", "bars", "cross"}


def unit(values):
    need(isinstance(values, list) and len(values) == 6 and
         all(type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 1e6 for v in values),
         "Supply six nonnegative finite components (at most 1e6) for this example")
    norm = math.hypot(*values)
    need(norm > 1e-12, "Cannot normalize a zero or near-zero projection")
    return [v/norm for v in values]


def batch(d):
    """Pairs fix both axis orders. Targets must not be inferred from scores."""
    need(d["demo"] is True, "The schematic input glyphs require demo=true")
    label(d["source"])
    pairs = d["pairs"]
    need(isinstance(pairs, list) and len(pairs) == 3 and
         all(isinstance(p, dict) for p in pairs) and
         {p["symbol"] for p in pairs} == GLYPHS, "Use a ring, bars and cross exactly once")
    log_scale = d["log_scale"]
    need(type(log_scale) in (int, float) and math.isfinite(log_scale) and -10 <= log_scale <= 10,
         "Supply log_scale between -10 and 10")
    images, texts = [[unit(p[k]) for p in pairs] for k in ("image", "text")]
    logits = [[math.exp(log_scale) * math.fsum(a*b for a, b in zip(u, v))
               for v in texts] for u in images]
    return images, texts, logits


def word(c, x, y, text, size=17, color=INK, bold=False, anchor="middle"):
    c.text(x, y, text, size, color, anchor, bold, font=FACE)


def link(c, source, target, points, training=False):
    """Bind real endpoints. A turn is a waypoint, never an implicit operation."""
    c.group(f"edge-{source}-{target}")
    x, y = points[-1]
    u, v = points[-2]
    n = math.hypot(x-u, y-v)
    need(n >= 7 and (x == u or y == v), "Route the last segment orthogonally")
    dx, dy = (x-u)/n, (y-v)/n
    color = GREY if training else INK
    element(c.g, "polyline", points=" ".join(f"{a},{b}" for a,b in points),
            fill="none", stroke=color, stroke_width=1.65, stroke_dasharray="5 3" if training else "none",
            data_source=source, data_target=target, data_arrow="end",
            data_phase="training" if training else "forward")
    tip = [(x,y), (x-7*dx+3.7*dy, y-7*dy-3.7*dx), (x-7*dx-3.7*dy, y-7*dy+3.7*dx)]
    element(c.g, "polygon", points=" ".join(f"{a},{b}" for a,b in tip),
            fill=color, data_arrow="tip")


def symbol(c, x, y, key):
    if key == "ring":
        c.dot(x, y, 13, BLUE)
        c.dot(x, y, 6.5, WHITE)
    elif key == "bars":
        for i in (-1,0,1):
            c.rect(x+i*9-3, y-12, 6, 24, BLUE)
    else:
        c.rect(x-13, y-4, 26, 8, BLUE)
        c.rect(x-4, y-13, 8, 26, BLUE)


def lane(c, pairs, matrix, kind, y, color):
    c.group(kind)
    for i, p in enumerate(pairs):
        x = 32 + 50*i
        if kind == "image":
            c.rect(x-21, y-21, 42, 42, blend(color, .06), blend(color, .58), 2)
            symbol(c, x, y, p["symbol"])
        else:
            word(c, x, y, p["symbol"], 18, color, True)
    c.group(kind+"-encoder")
    for i in (2,1,0):
        c.rect(188+4*i, y-24-4*i, 96, 56, blend(color, .14+.10*i), color, 3)
    word(c, 236, y-7, kind.capitalize(), 18, INK, True)
    word(c, 236, y+14, "encoder", 18)
    c.group(kind+"-projection")
    c.rect(323, y-22, 76, 44, blend(color,.07), color, 2)
    word(c, 361, y-9, "Linear")
    word(c, 361, y+10, "map")
    c.group(kind+"-norm")
    c.dot(451, y, 22, WHITE, color)
    word(c, 451, y, "L₂", 18, color, True)
    c.group(kind+"-features")
    for i, row in enumerate(matrix):
        for j, v in enumerate(row):
            c.rect(502+16*j, y-23+16*i, 14, 14, blend(color, .08+.92*v))
    for src, dst, start, end in [
            ("","-encoder",158,187),("-encoder","-projection",292,322),
            ("-projection","-norm",400,428),("-norm","-features",474,501)]:
        link(c, kind+src, kind+dst, [(start,y),(end,y)])
    offset = 94 if kind == "image" else 146
    link(c, kind+"-features", "logits", [(596,y),(619,y),(619,offset),(647,offset)])


def training(d):
    need(d.get("view", "paper") == "paper", "Use paper view for the training schematic")
    need(d.get("typography","standard") == "standard", "Use standard type for this schematic")
    images, texts, logits = batch(d)
    c = Canvas(d, 239, heading=False)
    c.group("stages")
    for left, right, title in [
            (8,157,"Paired inputs"),(181,399,"Encoders & projections"),
            (425,596,"Unit embeddings"),(622,765,"Scaled cosine"),(786,964,"Symmetric loss")]:
        word(c,(left+right)/2,15,title,18,INK,True)
        c.line(left,31,right,31,LINE,1.2)
    lane(c, d["pairs"], images, "image", 77, BLUE)
    lane(c, d["pairs"], texts, "text", 163, TEAL)
    c.group("pairing")
    for x in (32,82,132):
        c.line(x,108,x,142,LINE,1.2)
        for end in (108,142):
            c.dot(x,end,2,LINE)
    c.group("logits")
    word(c,693,57,"Text columns",16,TEAL,True)
    for i, row in enumerate(logits):
        for j, v in enumerate(row):
            x, y = 649 + 30*j, 76 + 30*i
            c.rect(x,y,27,27,blend(GREY, .09+.72*v/math.exp(d["log_scale"])))
            if i == j:
                c.rect(x+3,y+3,21,21,"none",WHITE)
                c.rect(x-1,y-1,29,29,"none",INK)
    word(c,693,182,"Image rows",16,BLUE,True)
    for k,y,side in [("row",77,"Row CE"),("column",163,"Column CE")]:
        c.group(k+"-loss")
        c.rect(787,y-18,100,36,FOG,GREY,3)
        word(c,837,y,side,17)
        at = 94 if k == "row" else 146
        link(c,"logits",k+"-loss",[(737,at),(762,at),(762,y),(786,y)],True)
    c.group("loss")
    c.dot(934,120,29,blend(TEAL,.10),TEAL)
    word(c,934,120,"Mean",17,TEAL,True)
    link(c,"row-loss","loss",[(888,77),(934,77),(934,90)],True)
    link(c,"column-loss","loss",[(888,163),(934,163),(934,150)],True)
    c.group("legend")
    c.line(8,205,964,205,LINE,1.1)
    word(c,8,222,"Synthetic example",16,GREY,True,"start")
    for i in range(6):
        c.rect(200+12*i,216,11,12,blend(GREY,.1+.15*i))
    word(c,282,222,"Low to high",16,GREY,anchor="start")
    c.rect(421,215,14,14,WHITE,INK)
    word(c,445,222,"Paired target",16,GREY,anchor="start")
    c.line(596,222,633,222,GREY,1.6,True)
    word(c,642,222,"Training only",16,GREY,anchor="start")
    word(c,964,222,"CE = cross-entropy",16,GREY,anchor="end")
    if __package__:
        from .method_graph import verify
    else:
        from method_graph import verify
    verify(d["graph"], c.root)
    return c
