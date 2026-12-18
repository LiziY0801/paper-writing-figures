"""Two queries, a shared index and a per-document maximum. Two units per point."""
if __package__:
    from .svg_core import Canvas, element, need, strings, label
else:
    from svg_core import Canvas, element, need, strings, label


INK, GREY, EDGE, RULE = "#26272B", "#525259", "#99A5A9", "#BCC5C8"
PINE, MINT, TINT = "#006761", "#B7D6CE", "#E7F2EF"
PLUM, BLUSH, WHITE = "#784061", "#F5EAF1", "#FFFFFF"
SERIF = "Times New Roman, Times, serif"


def _inputs(d):
    need(d["style"] == "I-compact", "Expected style I-compact")
    query = strings(d["query"], 4)
    match, synonym = strings(d["match"], 2), strings(d["synonym"], 2)
    need(all(len(s.split()) == 1 for s in query + match + synonym),
         "Use one word per element in query, match and synonym")
    pairs = [query[i:i+2] for i in range(3)]
    need(pairs.count(match) == 1, "Match must occur once as an adjacent pair in the query")
    need(synonym not in pairs, "Choose a synonym not already in the query")
    rows = d["entries"]
    need(isinstance(rows, list) and len(rows) == 4, "I-compact needs four documents")
    for key in ("id", "label"):
        need(len({label(r[key]) for r in rows}) == 4, f"Use a unique {key} for each document")
    for r in rows:
        for key in ("original", "expanded"):
            v = r[key]
            need(type(v) in (float, int) and 0 <= v <= 1 and round(v, 2) == v,
                 "Use scores between 0 and 1 with at most two decimal places")
    rows = sorted(rows, key=lambda r: -r["original"])
    best = [max(r["original"], r["expanded"]) for r in rows]
    need(len(set(best)) == len({r["original"] for r in rows}) == 4,
         "Resolve ties in the original and merged rankings before drawing")
    order = sorted(range(4), key=lambda i: -best[i])
    return query, pairs.index(match), synonym, rows, best, order


def _down(c, x, y, tip, color):
    c.line(x, y, x, tip-6, color, 1.4)
    element(c.g, "polygon", points=f"{x},{tip} {x-3.3},{tip-7} {x+3.3},{tip-7}", fill=color)


def _stack(c, x, y, width, height):
    for offset in (8, 4, 0):
        c.rect(x+offset, y-offset, width, height, WHITE, EDGE if offset else GREY, 1.5)


def _queries(c, query, hit):
    c.group("query-split")
    c.text(57, 19, "Reader query", 15, INK, "middle", True)
    _stack(c, 5, 48, 105, 49)
    for j in range(2):
        c.text(57.5, 63+19*j, " ".join(query[2*j:2*j+2]), 14, INK, "middle", width=98)
    c.arrow(111, 73, 163, GREY)
    c.dot(137, 73, 2.8, GREY)
    c.path("M137 73 V17 H177", GREY, 1.5)
    c.text(233, 17, "Original query", 14, GREY, "middle", True)
    c.arrow(289, 17, 314, GREY)
    c.group("adjacent-pair-match")
    c.text(213, 38, "Adjacent pairs", 14, INK, "middle", True)
    for selected in (False, True):
        for i in range(3):
            if (i == hit) != selected:
                continue
            color = PINE if selected else EDGE
            for j in (i, i+1):
                c.line(182, 52+j*14, 245, 59+i*14, color, 1.65 if selected else 1.1)
            c.dot(247, 59+i*14, 4.7, PINE if selected else WHITE, color)
    for i in range(4):
        match = i in (hit, hit+1)
        c.rect(170, 47+14*i, 13, 10, MINT if match else WHITE, PINE if match else GREY)
    c.text(211, 111, "Phrase match", 14, PINE, "middle", True)
    c.path(f"M255 {59+14*hit} H274 V73", PINE, 1.65)
    c.arrow(274, 73, 300, PINE)
    c.group("query-expansion")
    for j in (0, 1):
        n, y = (4, 17) if j == 0 else (6, 73)
        for i in range(n):
            c.rect(352-8*n+16*i, y-7, 13, 14, (GREY if i % 2 == 0 else EDGE) if i < 4 else PINE)
        c.arrow(358+n*8, y, 436, PINE if j else GREY)
    c.text(352, 47, "Append synonym", 14, PINE, "middle", True)
    c.path("M368 61 V57 H397 V61", PINE, 1.25)
    c.text(352, 99, "Expanded query", 14, PINE, "middle")


def _search(c, index, rows, best, order):
    c.group("shared-index")
    _stack(c, 440, 11, 106, 83)
    for k in range(3):
        c.line(465, 28+7*k, 486-3*k, 28+7*k, GREY, 1.65)
    c.dot(501, 33, 11, WHITE, GREY)
    c.line(509, 41, 519, 51, GREY, 3)
    c.text(493, 62, index, 14, INK, "middle", True, width=100)
    c.text(493, 81, "Search twice", 14, GREY, "middle")
    c.group("score-vectors")
    for j, (key, y, color) in enumerate((("original", 17, GREY), ("expanded", 73, PINE))):
        c.arrow(557, y, 582, color)
        for i, r in enumerate(rows):
            yy = y-14+8*i
            c.rect(587, yy, 86, 5, "#ECEEEE")
            c.rect(587, yy, round(86*r[key], 2), 5, color)
        c.text(630, y+26, "Original" if j == 0 else "Expanded", 14, color, "middle")
    c.group("per-document-maximum")
    c.path("M679 17 H747", GREY, 1.5)
    _down(c, 747, 17, 55, GREY)
    c.arrow(679, 73, 715, PINE)
    element(c.g, "ellipse", cx=747, cy=73, rx=27, ry=16, stroke=INK, fill=WHITE, stroke_width=1.6)
    c.text(747, 72, "max", 16, INK, "middle", True)
    c.text(747, 105, "Per document", 14, INK, "middle", True)
    c.arrow(778, 73, 805, GREY)
    c.group("sorted-results")
    c.text(885, 14, "Sort by score", 15, INK, "middle", True)
    for i in range(4):
        color = PINE if i == order[0] else PLUM if i == 0 else EDGE
        c.rect(810, 33+13*i, 43, 7, "#ECEEEE")
        c.rect(810, 33+13*i, round(43*best[i], 2), 7, color)
        yy = 33+13*order.index(i)
        c.rect(909, yy, 43, 7, "#ECEEEE")
        c.rect(909, yy, round(43*best[i], 2), 7, color)
    for i in reversed(order):
        y1, y2 = 36.5+13*i, 36.5+13*order.index(i)
        color = PINE if i == order[0] else PLUM if i == 0 else EDGE
        curve = f"M857 {y1} C877 {y1} 885 {y2} 905 {y2}"
        c.path(curve, WHITE, 5)
        c.path(curve, color, 2.2 if i == order[0] else 1.4)
    c.path("M956 36 L960 40 L967 32", PINE, 2.25)
    c.text(885, 103, rows[order[0]]["label"], 15, PINE, "middle", True, width=155)


def _details(c, query, hit, synonym, rows, best, order, demo):
    c.group("phrase-detail")
    c.line(4, 124, 968, 124, RULE, 1.15)
    c.line(478, 131, 478, 259, RULE, 1.15)
    c.text(5, 140, "Query expansion", 17, INK, bold=True, font=SERIF)
    if demo:
        c.text(463, 140, "Synthetic example", 14, GREY, "end")
    for i, word in enumerate(query):
        x = 5+115*i
        selected = i in (hit, hit+1)
        c.rect(x, 158, 111, 24, TINT if selected else WHITE, MINT if selected else RULE)
        c.text(x+55.5, 170, word, 14, PINE if selected else GREY, "middle", selected, width=104)
    mid = 118+115*hit
    c.path(f"M{mid-110} 186 v5 h220 v-5", PINE, 1.35)
    _down(c, mid, 191, 204, PINE)
    c.text(mid, 212, "Catalog synonym", 14, PINE, "middle", True)
    c.text(5, 244, "Search", 14, INK, bold=True)
    c.text(69, 244, " ".join(query), 14, GREY, width=209)
    c.text(294, 244, "+", 16, PINE, "middle", True)
    c.rect(310, 231, 151, 26, TINT)
    c.text(385.5, 244, " ".join(synonym), 15, PINE, "middle", True, width=140)

    c.group("merge-detail")
    c.text(493, 140, "Score by document", 17, INK, bold=True, font=SERIF)
    c.text(967, 140, "Higher score retained", 14, GREY, "end")
    c.text(493, 165, "Document", 14, GREY, bold=True)
    for x, s in zip((706, 805, 898, 964), ("Original", "Expanded", "Maximum", "Rank")):
        c.text(x, 165, s, 14, GREY, "end", True)
    c.line(493, 177, 967, 177, RULE, 1.10)
    for i, r in enumerate(rows):
        c.group(f"document-{i+1}")
        y = 188+20*i
        top = i == order[0]
        color = PINE if top else PLUM if i == 0 else INK
        if top:
            c.rect(490, y-9, 478, 19, TINT)
        c.text(493, y, r["label"], 14, color, bold=top, width=145)
        for x, key in ((706, "original"), (805, "expanded")):
            c.text(x, y, f"{r[key]:.2f}", 14, color if r[key] == best[i] else GREY,
                   "end", r[key] == best[i])
        c.text(898, y, f"{best[i]:.2f}", 14, color, "end", top)
        c.text(956, y, str(order.index(i)+1), 14, color, "middle", top)


def compact(d) -> Canvas:
    query, hit, synonym, rows, best, order = _inputs(d)
    c = Canvas(d, 264, heading=False)
    _queries(c, query, hit)
    _search(c, label(d["index"]), rows, best, order)
    _details(c, query, hit, synonym, rows, best, order, d["demo"])
    return c
