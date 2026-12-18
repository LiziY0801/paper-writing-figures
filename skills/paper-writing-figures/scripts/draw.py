"""Render a compact, editable SVG from a JSON figure specification. Python 3.9+."""
import argparse
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

# Also support loading draw.py by absolute file path from a notebook.
if __package__:
    from .svg_core import (Canvas, label, need, strings, INK, GREY, LINE, FOG, BLUE,
                           PALE, TEAL, GREEN, RUST, WARM, WHITE)
else:
    folder = str(Path(__file__).resolve().parent)
    if folder not in sys.path:
        sys.path.insert(0, folder)
    from svg_core import (Canvas, label, need, strings, INK, GREY, LINE, FOG, BLUE,
                          PALE, TEAL, GREEN, RUST, WARM, WHITE)


def overview(d):
    n, sub, count = (d[k] for k in ("population", "subset", "cases"))
    need(all(type(v) is int for v in (n, sub, count)) and 0 < count <= sub <= n,
         "Require integer counts with 0 < cases <= subset <= population")
    need(n < 10**9, "Use a compact population display for a billion or more units")
    need(isinstance(d["branches"], list) and len(d["branches"]) == 2, "F needs two branches")
    c = Canvas(d, 314)
    c.group("population")
    c.text(12, 72, "a", 20, bold=True)
    c.text(39, 72, d["subset_label"], 18, bold=True, width=338)
    c.text(12, 102, f"{sub:,} of {n:,} {label(d['unit'])}", 16, GREY, width=363)
    c.line(393, 61, 393, 298, LINE, 1.3)
    if sub <= 100:
        cols = min(10, max(1, math.ceil(math.sqrt(sub * 1.25))))
        rows = math.ceil(sub / cols)
        pitch = min(34, 162 / cols, 158 / rows)
        for j in range(sub):
            x = 97 + (j % cols - (cols-1)/2) * pitch
            y = 205 + (j // cols - (rows-1)/2) * pitch
            c.dot(round(x, 2), round(y, 2), round(pitch * .31, 2),
                  BLUE if j < count else WHITE, BLUE if j < count else LINE)
        c.text(97, 295, d.get("dot_label", "One dot per unit"), 14, GREY, "middle", width=162)
    else:
        c.rect(16, 164, 156, 23, FOG)
        c.rect(16, 164, round(156 * count / sub, 6), 23, BLUE)
        c.text(94, 216, f"{count:,} / {sub:,}", 16, BLUE, "middle", True, width=157)
        c.text(94, 242, "Share of subset", 14, GREY, "middle")
    for j, (v, key) in enumerate(((count, "hit_label"), (sub-count, "other_label"))):
        y = 157 + 79*j
        c.dot(201, y, 6.3, WHITE if j else BLUE, LINE if j else BLUE)
        c.text(218, y, f"{v:,}", 21, GREY if j else BLUE, bold=True, width=157)
        c.text(195, y+28, d[key], 16, width=181)
    c.group("one-observation")
    c.text(414, 72, "b", 20, bold=True)
    c.text(441, 72, d["example_label"], 18, BLUE, bold=True, width=505)
    c.text(414, 103, d["example"], 17, width=544)
    start = 228 + 13*len(f'{count:,}')
    c.line(start, 157, 431, 157, BLUE, 1.7, True)
    c.dot(431, 157, 3.7)
    c.line(431, 157, 431, 251, BLUE, 1.7)
    for j, row in enumerate(d["branches"]):
        variant, observation, result = strings(row, 3)
        c.group("comparison-" + str(j+1))
        color = BLUE if j else GREY
        y = 166 + j*85
        c.arrow(431, y, 453, color)
        c.rect(455, y-31, 505, 62, PALE if j else FOG, r=5)
        c.text(470, y, variant, 16, color, bold=True, width=151)
        c.line(632, y-17, 632, y+17, LINE)
        c.text(647, y, observation, 16, width=176)
        c.arrow(831, y, 853, color)
        c.text(902, y, result, 17, color, "middle", True, width=86)
    return c


def rrf_scores(d, ids):
    """Compare two complete rankings with the same two plus a third."""
    lists = d["rankings"]
    need(isinstance(lists, list) and len(lists) == 3, "RRF needs three ranked lists")
    need(all("before" not in row and "after" not in row for row in d["entries"]),
         "RRF derives its own scores. Omit per-item scores.")
    positions = []
    for order in lists:
        order = strings(order, len(ids))
        need(set(order) == set(ids), "Each ranking must contain every ID exactly once")
        positions.append({key: rank for rank, key in enumerate(order, 1)})
    # Sorting the displayed scores is safe because ranking() rejects rounded ties.
    return {key: [round(1000 * math.fsum(1 / (60 + r[i]) for r in positions[:n]), 2)
                  for i in ids] for key, n in (("before", 2), ("after", 3))}


def ranking(d):
    rows = d["entries"]
    need(isinstance(rows, list) and 2 <= len(rows) <= 8, "H needs 2 to 8 items")
    ids = [label(r["id"]) for r in rows]
    names = [label(r["label"]) for r in rows]
    need(len(set(ids)) == len(rows) == len(set(names)), "Use unique item IDs and labels")
    focus = ids.index(label(d["focus"]))
    operator = d.get("operator", "scores")
    need(operator in ("scores", "rrf"), "Choose scores or rrf for H")
    fused = rrf_scores(d, ids) if operator == "rrf" else None
    scores, ranks = {}, {}
    for key in ("before", "after"):
        values = fused[key] if fused else [r[key] for r in rows]
        need(all(type(v) in (int, float) and math.isfinite(v) for v in values), "Use finite scores")
        need(len(set(values)) == len(rows), "Ties need an explicit policy. Adapt H before rendering.")
        scores[key] = [f"{v:.2f}" if fused else str(v).replace("-", "−") for v in values]
        ranks[key] = {i: pos for pos, i in enumerate(sorted(range(len(rows)), key=values.__getitem__, reverse=True))}
    c = Canvas(d, 108 + len(rows)*49)
    c.group("columns")
    c.text(12, 70, d["before"], 17, bold=True, width=164)
    c.text(949, 70, d["after"], 17, anchor="end", bold=True, width=164)
    c.text(486, 70, label(d["item"]) + " rank", 16, GREY, "middle", True, width=203)
    for x in (282, 690):
        c.text(x, 70, d["score_label"], 15, GREY, "middle", width=158)
    for i in sorted(range(len(rows)), key=lambda i: (i == focus, ranks["before"][i] == 0)):
        l, r = ranks["before"][i], ranks["after"][i]
        active = i == focus
        alt = l == 0 and not active
        color, fill = (TEAL, GREEN) if active else (RUST, WARM) if alt else (GREY, FOG)
        c.group("item-" + str(i+1))
        yl, yr = 114+49*l, 114+49*r
        curve = f"M 359 {yl} C 467 {yl} 505 {yr} 613 {yr}"
        c.path(curve, WHITE, 10 if active else 7)
        c.path(curve, color if active or alt else LINE, 4.1 if active else 2.2)
        for right, y, rank in ((False, yl, l), (True, yr, r)):
            c.rect(651 if right else 12, y-18, 309, 36, fill, r=3)
            x = 629 if right else 343
            c.dot(x, y, 12, color if active or alt else WHITE, color if active or alt else LINE)
            c.text(x, y, str(rank+1), 16, WHITE if active or alt else GREY, "middle", True)
            c.text(747 if right else 24, y, names[i], 16, color, bold=active, width=198)
            c.text(690 if right else 282, y, scores["after" if right else "before"][i],
                   16, color, "middle", active, width=69)
    return c


def pipeline(d):
    need(isinstance(d["paths"], list) and len(d["paths"]) == 2, "I needs two paths")
    need(isinstance(d["insets"], list) and len(d["insets"]) == 2, "I needs two insets")
    c = Canvas(d, 371)

    def box(x, y, w, lines, accent=False):
        a, b = strings(lines, 2)
        c.rect(x, y-29, w, 58, PALE if accent else WHITE, BLUE if accent else GREY, 5)
        c.text(x+w/2, y-10, a, 17, BLUE if accent else INK, "middle", True, width=w-16)
        c.text(x+w/2, y+12, b, 15, GREY, "middle", width=w-16)

    c.group("main-path")
    box(12, 128, 163, d["input"])
    box(270, 90, 193, d["paths"][0])
    box(270, 166, 193, d["paths"][1], True)
    box(559, 128, 163, d["merge"])
    box(788, 128, 172, d["output"])
    c.line(175, 128, 218, 128)
    c.dot(218, 128, 4, GREY)
    for j, y in enumerate((90, 166)):
        color = BLUE if j else GREY
        c.line(218, 128, 218, y, color, 2)
        c.arrow(218, y, 270, color)
        c.line(463, y, 510, y, color, 2)
        c.line(510, y, 510, 128, color, 2)
    c.dot(510, 128, 4, GREY)
    c.arrow(510, 128, 559)
    c.arrow(722, 128, 788)
    for j, inset in enumerate(d["insets"]):
        target = ("lower", "merge")[j]
        need(inset["target"] == target, "Insets must expand the lower path then merge")
        c.group(target + "-detail")
        center, top = [(366.5, 195), (640.5, 157)][j]
        c.line(center, top, center, 224, BLUE, 1.5, True)
        c.dot(center, top, 3.6)
        x = 12 + j*489
        c.line(x, 224, x+459, 224, LINE)
        c.text(x, 246, "ab"[j], 20, BLUE, bold=True)
        c.text(x+27, 246, inset["title"], 18, bold=True, width=420)
        left, right = strings(inset["steps"], 2)
        for n, s in enumerate((left, right)):
            xx = x+261*n
            c.rect(xx, 270, 198, 36, PALE if n else FOG, r=4)
            c.text(xx+99, 288, s, 16, BLUE if n else INK, "middle", bool(n), width=180)
        c.arrow(x+211, 288, x+248, BLUE)
        c.text(x, 336, inset["note"], 15, GREY, width=455)
    return c


def render(data):
    style = label(data["style"])
    choices = {"F": overview, "H": ranking, "I": pipeline}
    if style == "case":
        if __package__:
            from .vertical_case import case
        else:
            from vertical_case import case
        choices[style] = case
    if style == "I-compact":
        operator = data.get("operator", "lookup")
        need(operator in ("lookup", "attention"), "Choose lookup or attention for I-compact")
        if operator == "attention":
            if __package__:
                from .attention import attention
            else:
                from attention import attention
            choices[style] = attention
        else:
            if __package__:
                from .compact_pipeline import compact
            else:
                from compact_pipeline import compact
            choices[style] = compact
    need(style in choices, "Choose F, H, I, case or I-compact")
    canvas = choices[style](data)
    ET.indent(canvas.root)
    return ET.tostring(canvas.root, encoding="utf-8", xml_declaration=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--force", action="store_true", help="Replace an existing SVG")
    args = p.parse_args()
    try:
        need(args.output.suffix.lower() == ".svg", "Choose an .svg output file")
        need(args.input.resolve() != args.output.resolve(), "Choose a different output path")
        svg = render(json.loads(args.input.read_text(encoding="utf-8-sig")))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("wb" if args.force else "xb") as f:
            f.write(svg)
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
