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
    c.note(414, 103, d["example"], 17, width=544)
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
        c.note(647, y, observation, 16, width=176)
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


def _fusion_paper(d, ids, names, focus, ranks):
    """Keep the source rankings quiet, then follow one named item through the fusion."""
    n = len(ids)
    bottom = 54 + 33*n
    c = Canvas(d, bottom, heading=False)
    c.group("inputs")
    c.text(6, 14, "Input rankings", 17, bold=True)
    c.text(268, 14, "Reciprocal rank fusion", 17, bold=True)
    c.text(966, 14, "Synthetic example" if d["demo"] else d["context"], 15.5, GREY, "end", width=310)
    def y(i):
        return 69 + 33*i

    c.text(26, 39, "Rank", 15.5, GREY, "middle")
    for j in range(n):
        c.text(26, y(j), str(j+1), 15.5, GREY, "middle")
    for j, order in enumerate(d["rankings"]):
        x = (85, 139, 208)[j]
        c.group(f"list-{j+1}")
        if j == 2:
            c.rect(x-26, 26, 52, bottom-29, PALE, r=2)
        c.text(x,39,("L1","L2","+ L3")[j], 15.5,BLUE if j==2 else GREY,"middle",j==2)
        for pos, key in enumerate(order):
            active = key.strip() == ids[focus]
            c.text(x, y(pos), key, 16, TEAL if active else GREY, "middle", active, width=42)
            if active:
                c.line(x-11,y(pos)+11,x+11,y(pos)+11,TEAL,2)
    c.group("columns")
    c.text(268,39,d["before"],16,GREY,width=180)
    c.text(962,39,d["after"],16,GREY,"end",width=180)
    c.line(6,53,234,53,LINE,1.1)
    c.line(268,53,966,53,LINE,1.1)
    for i in sorted(range(n), key=lambda j: j == focus):
        active = i == focus
        l,r = ranks["before"][i],ranks["after"][i]
        a,b = y(l),y(r)
        c.group(f"item-{i+1}")
        curve = f"M426 {a} C584 {a} 643 {b} 806 {b}"
        if active:
            c.path(curve,WHITE,9)
        c.path(curve,TEAL if active else LINE,4.0 if active else 1.9)
        for after,x,h,k in ((False,415,a,l),(True,817,b,r)):
            c.dot(x,h,11,TEAL if active else WHITE,TEAL if active else LINE)
            c.text(x,h,str(k+1), 15.5,WHITE if active else GREY,"middle",active)
            c.note(962 if after else 268,h,names[i],16,TEAL if active else GREY,
                   "end" if after else "start",active,width=126)
    return c


def fusion_diagram(d, ids, names, focus, scores, ranks):
    """Link rows by ID. Leave precisely one slot per document in both views."""
    n = len(ids)
    foot = 58 + 35 * n
    if d.get("view", "paper") == "paper":
        return _fusion_paper(d, ids, names, focus, ranks)
    c = Canvas(d, foot + 31, heading=False)

    def row_y(index):
        return 70 + 35 * index

    c.group("inputs")
    c.text(6, 13, "Input rankings", 18, bold=True)
    c.text(277, 13, "Reciprocal rank fusion", 18, bold=True)
    c.text(966, 13, "Synthetic example" if d["demo"] else d["context"],
           14, GREY, "end", width=285)
    c.line(255, 5, 255, foot - 5, LINE, 1.1)
    c.text(25, 41, "Rank", 14, GREY, "middle")
    for i in range(n):
        c.text(25, row_y(i), str(i + 1), 15, GREY, "middle")
    for j, order in enumerate(d["rankings"]):
        x = (92, 151, 211)[j]
        c.group(f"list-{j+1}")
        if j == 2:
            c.rect(x - 28, 27, 56, foot - 33, PALE, r=2)
        c.text(x, 41, ("L1", "L2", "+ L3")[j], 16, BLUE if j == 2 else GREY, "middle", True)
        for pos, key in enumerate(order):
            y = row_y(pos)
            chosen = key.strip() == ids[focus]
            if chosen:
                c.rect(x - 21, y - 13, 42, 26, TEAL, r=2)
            c.text(x, y, key, 17, WHITE if chosen else INK, "middle", chosen, width=39)

    c.group("columns")
    c.text(277, 40, d["before"], 16, BLUE, bold=True, width=181)
    c.text(966, 40, d["after"], 16, BLUE, "end", True, width=181)
    c.text(622, 40, d["score_label"], 15, GREY, "middle", width=218)
    for i in sorted(range(n), key=lambda i: i == focus):
        active = i == focus
        color = TEAL if active else INK
        left, right = ranks["before"][i], ranks["after"][i]
        yl, yr = row_y(left), row_y(right)
        c.group(f"item-{i+1}")
        start, end = (470,773)
        curve = f"M {start+12} {yl} C 587 {yl} 656 {yr} {end-12} {yr}"
        if active:
            c.path(curve, WHITE, 9)
        c.path(curve, TEAL if active else LINE, 4.5 if active else 1.9)
        for after, x, y, rank in ((False, start, yl, left), (True, end, yr, right)):
            if active:
                c.rect(791 if after else 274, y - 13, 176 if after else 169, 26, GREEN, r=2)
            c.dot(x, y, 12, TEAL if active else WHITE, TEAL if active else LINE)
            c.text(x, y, str(rank + 1), 15, WHITE if active else GREY, "middle", active)
            c.note(961 if after else 280, y, names[i], 16, color,
                   "end" if after else "start", active, width=105)
            c.text(798 if after else 435, y, scores["after" if after else "before"][i],
                       16, TEAL if active else GREY, "start" if after else "end", active)

    c.group("contributions")
    c.line(6, foot, 966, foot, LINE, 1.2)
    key = ids[focus]
    positions = [1 + strings(order, n).index(key) for order in d["rankings"]]
    y = foot + 17
    c.text(6, y, f"Ranks of {key}", 16, TEAL, bold=True, width=146)
    c.text(236, y, "(" + ", ".join(map(str, positions)) + ")", 16, INK, "end", True)
    terms = [f"1/{60+p}" for p in positions]
    c.text(277, y, f"1,000 × ({terms[0]} + {terms[1]}", 16, INK)
    c.rect(426, y - 12, 54, 23, GREEN, r=1)
    c.text(453, y, "+ " + terms[2], 16, TEAL, "middle", True)
    c.text(484, y, ")  ≈  " + scores["after"][focus], 16, INK, bold=True)
    c.text(966, y, "Each list contributes 1 / (60 + rank).", 15, GREY, "end")
    return c


def ranking(d):
    rows = d["entries"]
    need(isinstance(rows, list) and 1 <= len(rows) <= 8, "H needs 1 to 8 items")
    need(all(isinstance(r, dict) and {"id", "label"} <= r.keys() for r in rows),
         "Give each entry an ID and label")
    ids = [label(r["id"]) for r in rows]
    names = [label(r["label"]) for r in rows]
    need(len(set(ids)) == len(rows) == len(set(names)), "Use unique item IDs and labels")
    key = label(d["focus"])
    need(key in ids, "The highlighted item must occur in every ranking")
    focus = ids.index(key)
    operator = d.get("operator", "scores")
    need(operator in ("scores", "rrf"), "Choose scores or rrf for H")
    need(operator == "rrf" or "rankings" not in d,
         "Do not mix scored items with raw rankings. Use operator rrf to derive the scores.")
    fused = rrf_scores(d, ids) if operator == "rrf" else None
    scores, ranks = {}, {}
    for key in ("before", "after"):
        values = fused[key] if fused else [r[key] for r in rows]
        need(all(type(v) in (int, float) and math.isfinite(v) for v in values), "Use finite scores")
        need(len(set(values)) == len(rows), "Ties need an explicit policy. Adapt H before rendering.")
        scores[key] = [f"{v:.2f}" if fused else str(v).replace("-", "−") for v in values]
        ranks[key] = {i: pos for pos, i in enumerate(sorted(range(len(rows)), key=values.__getitem__, reverse=True))}
    need(type(d.get("show_lists", False)) is bool, "show_lists must be true or false")
    if d.get("show_lists", False):
        need(fused, "show_lists requires the rrf operator")
        return fusion_diagram(d, ids, names, focus, scores, ranks)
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
            c.note(747 if right else 24, y, names[i], 16, color, bold=active, width=198)
            c.text(690 if right else 282, y, scores["after" if right else "before"][i],
                   16, color, "middle", active, width=69)
    return c


def pipeline(d):
    """A split is optional. Insets expand only the operations the author selects."""
    paths, insets = d["paths"], d.get("insets", [])
    need(isinstance(paths, list) and 1 <= len(paths) <= 3, "I needs one to three paths")
    need(isinstance(insets, list) and len(insets) <= 2, "Use zero to two insets")
    targets = [r["target"] for r in insets]
    need(targets in ([], ["lower"], ["merge"], ["lower", "merge"]),
         "Expand the final path (lower), merge, or both in reading order")
    n = len(paths)
    bottom = 118+76*(n-1)
    mid = 89+38*(n-1)
    c = Canvas(d, bottom+(177 if insets else 19))

    def box(x, y, w, lines, accent=False):
        a, b = strings(lines, 2)
        c.rect(x, y-29, w, 58, PALE if accent else WHITE, BLUE if accent else GREY, 4)
        c.text(x+w/2, y-10, a, 17, BLUE if accent else INK, "middle", True, width=w-16)
        c.note(x+w/2, y+12, b, 15, GREY, "middle", width=w-16)

    c.group("main-path")
    box(12, mid, 163, d["input"])
    box(559, mid, 163, d["merge"])
    box(788, mid, 172, d["output"])
    if n == 1:
        box(270, mid, 193, paths[0], "lower" in targets)
        c.arrow(175, mid, 270)
        c.arrow(463, mid, 559)
    else:
        c.line(175, mid, 218, mid)
        c.line(218, 89, 218, bottom-29, GREY, 1.6)
        c.line(510, 89, 510, bottom-29, GREY, 1.6)
        for j, lines in enumerate(paths):
            y = 89+76*j
            accent = j == n-1 and "lower" in targets
            color = BLUE if accent else GREY
            box(270, y, 193, lines, accent)
            c.arrow(218, y, 270, color)
            c.line(463, y, 510, y, color, 1.6)
        for x in (218, 510):
            c.dot(x, mid, 3.5, GREY)
        c.arrow(510, mid, 559)
    c.arrow(722, mid, 788)
    for j, inset in enumerate(insets):
        target = inset["target"]
        c.group(target + "-detail")
        center, top = (366.5, bottom) if target == "lower" else (640.5, mid+29)
        c.line(center, top, center, bottom+29, BLUE, 1.5, True)
        c.dot(center, top, 3.6)
        both = len(insets) == 2
        x = 12+j*489 if both else center-229.5
        c.line(x, bottom+29, x+459, bottom+29, LINE)
        if both:
            c.text(x, bottom+51, "ab"[j], 20, BLUE, bold=True)
        c.text(x+(27 if both else 0), bottom+51, inset["title"], 18, bold=True, width=420)
        for k, step in enumerate(strings(inset["steps"], 2)):
            xx = x+261*k
            c.rect(xx, bottom+75, 198, 36, PALE if k else FOG, r=4)
            c.text(xx+99, bottom+93, step, 16, BLUE if k else INK, "middle", bool(k), width=180)
        c.arrow(x+211, bottom+93, x+248, BLUE)
        c.note(x, bottom+141, inset["note"], 15, GREY, width=455)
    return c


def render(data, *, palette=None, view=None, typography=None):
    if __package__:
        from .themes import apply_palette
    else:
        from themes import apply_palette
    need(isinstance(data, dict), "Expected a JSON object")
    theme = data.get("palette", "pine") if palette is None else palette
    style = label(data["style"])
    if view is not None:
        data = dict(data, view=view)
    if typography is not None:
        data = dict(data, typography=typography)
    need(data.get("typography", "standard") in ("standard", "mixed"),
         "Choose standard or mixed for typography")
    mode = data.get("view", "paper")
    need(mode in ("paper", "audit", "focus"), "Choose paper, audit or focus for view")
    if mode == "focus":
        need((style, data.get("operator")) in (("I", "clip"), ("I-compact", "attention")),
             "The focus view requires CLIP or self-attention")
    if style == "plot":
        if __package__:
            from .plots import plot
        else:
            from plots import plot
        return plot(data, theme)
    # Import only the chosen method so the generic layouts stay independent.
    from importlib import import_module
    methods = {
        ("method", "clip-training"): ("clip_training", "training"),
        ("F", "wire"): ("cot", "wire"),
        ("case", "bill"): ("cot", "bill"),
        ("case", "dpr"): ("dpr", "dpr"),
        ("case", "generic"): ("vertical_case", "case"),
        ("I", "clip"): ("clip_example", "clip"),
        ("I-compact", "attention"): ("attention", "attention"),
        ("I-compact", "lookup"): ("compact_pipeline", "compact"),
    }
    operator = label(data.get("operator", "lookup" if style == "I-compact" else "generic"))
    if (style, operator) in methods:
        module, name = methods[style, operator]
        mod = import_module("." + module, __package__) if __package__ else import_module(module)
        renderer = getattr(mod, name)
    elif style == "H":
        renderer = ranking
    else:
        need(operator == "generic" and style in ("F", "I"), "Unknown style or operator")
        renderer = overview if style == "F" else pipeline
    canvas = renderer(data)
    apply_palette(canvas.root, theme)
    ET.indent(canvas.root)
    return ET.tostring(canvas.root, encoding="utf-8", xml_declaration=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--palette", choices=["pine", "navy", "plum", "violet", "graphite"],
                   help="Override the JSON palette for this drawing")
    p.add_argument("--typography", choices=["standard", "mixed"],
                   help="Use mixed for handwritten diagram notes. Numeric plots keep standard type.")
    p.add_argument("--view", choices=["paper", "audit", "focus"],
                   help="Choose paper (default), audit, or focus for aligned CLIP and attention rows.")
    p.add_argument("--proof", action="store_true", help="Also export PDF, PNG, gray PNG and a layout report (Node + Playwright)")
    p.add_argument("--final-width-pt", type=float, metavar="POINTS",
                   help="Use the placement width in PDF points (1/72 inch) for --proof.")
    p.add_argument("--force", action="store_true", help="Replace existing outputs, including any requested proofs")
    args = p.parse_args()
    try:
        if args.final_width_pt is not None:
            need(args.proof and math.isfinite(args.final_width_pt) and args.final_width_pt > 0,
                 "Use a positive --final-width-pt with --proof")
        need(args.output.suffix.lower() == ".svg", "Choose an .svg output file")
        need(not args.output.is_symlink(), "Choose a regular file for output")
        need(args.input.resolve() != args.output.resolve(), "Choose a different output path")
        def unique_pairs(pairs):
            obj = {}
            for key, value in pairs:
                need(key not in obj, f"Duplicate JSON key {key!r}")
                obj[key] = value
            return obj
        data = json.loads(args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_pairs)
        svg = render(data, palette=args.palette, view=args.view, typography=args.typography)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if args.proof:
            if __package__:
                from .proof import export
            else:
                from proof import export
            export(svg, args.output, args.force, args.input, final_width_pt=args.final_width_pt)
        else:
            with args.output.open("wb" if args.force else "xb") as f:
                f.write(svg)
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RuntimeError, ImportError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
