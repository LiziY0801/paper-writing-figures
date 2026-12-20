"""Convert grouped method SVGs to editable diagrams.net cells (no external tools).

Only the small, untransformed svg_core vocabulary is supported. Coordinates are
in viewBox units. The SVG remains the source for exact typesetting and printing.
"""
import argparse
import math
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import unicodedata
import xml.etree.ElementTree as ET


FIELDS = {
    "svg": "width height viewBox role aria-labelledby",
    "g": "",
    "title": "",
    "desc": "",
    "text": "x y fill font-size font-family font-weight font-style text-anchor",
    "rect": "x y width height rx",
    "circle": "cx cy r",
    "line": "x1 y1 x2 y2",
    "polyline": "points",
    "polygon": "points",
}
PAINT = "fill stroke stroke-width stroke-dasharray stroke-linejoin stroke-linecap"


def number(value):
    if value is None or not math.isfinite(float(value)):
        raise ValueError(f"Missing or nonfinite SVG coordinate: {value!r}")
    return float(value)


def fmt(value):
    return format(value, ".12g")


def bounds(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def color(value):
    if not re.fullmatch(r"none|#[0-9a-fA-F]{6}", value):
        raise ValueError(f"Expected hex color or none, got {value!r}")
    return value


def label(node):
    get = node.get
    size = number(get("font-size"))
    text = node.text or ""
    family = get("font-family", "Arial").split(",")[0].strip(" '\"")
    if not re.fullmatch(r"[\w .-]+", family) or not text.strip() or not text.isprintable() or size <= 0:
        raise ValueError("Expected a plain single-line SVG text label")
    anchor = get("text-anchor", "start")
    weight, slant = get("font-weight", "normal"), get("font-style", "normal")
    if (anchor not in ("start", "middle", "end") or weight not in ("normal", "bold", "400", "700")
            or slant not in ("normal", "italic")):
        raise ValueError("Unsupported text anchor, weight or style")
    align, offset = {"start": ("left", 0), "middle": ("center", .5), "end": ("right", 1)}[anchor]
    flags = int(weight in ("bold", "700")) + 2 * int(slant == "italic")
    # Width is an estimate for selection only. The anchor stays fixed regardless
    # of the editor's font metrics. Invert Canvas.text's baseline adjustment.
    w = size * sum(1 if unicodedata.east_asian_width(c) in "WF" else .56 for c in text)
    h = 1.2 * size
    box = number(get("x")) - offset*w, number(get("y")) - .34*size - h/2, w, h
    style = (f"text;html=0;whiteSpace=nowrap;overflow=visible;spacing=0;align={align};"
             f"verticalAlign=middle;strokeColor=none;fillColor=none;fontFamily={family};"
             f"fontSize={fmt(size)};fontStyle={flags};fontColor={color(get('fill', '#000000'))};")
    return box, style, []


def primitive(node):
    kind, get = node.tag, node.get
    if kind == "text":
        return label(node)
    edge = kind in ("line", "polyline")
    stroke = color(get("stroke", "none"))
    fill = color(get("fill", "none" if edge else "#000000"))
    weight = number(get("stroke-width", "1"))
    if weight < 0 or (edge and (fill != "none" or stroke == "none")):
        raise ValueError("Invalid stroke width or connector paint")
    style = f"strokeColor={stroke};strokeWidth={fmt(weight)};fillColor={fill};"
    dash = get("stroke-dasharray", "none")
    if dash != "none":
        if not re.fullmatch(r"\d+(?:\.\d+)?(?:[ ,]+\d+(?:\.\d+)?)+", dash):
            raise ValueError("Unsupported dash pattern")
        style += f"dashed=1;fixDash=1;dashPattern={' '.join(dash.replace(',', ' ').split())};"
    if kind == "rect":
        box = tuple(number(get(k)) for k in ("x", "y", "width", "height"))
        r = number(get("rx", "0"))
        if r < 0:
            raise ValueError("Negative corner radius")
        style += f"rounded={int(r > 0)};absoluteArcSize=1;arcSize={fmt(2*r)};"
    elif kind == "circle":
        r = number(get("r"))
        box = number(get("cx"))-r, number(get("cy"))-r, 2*r, 2*r
        style = "ellipse;" + style
    else:
        if kind == "line":
            points = [(number(get("x"+i)), number(get("y"+i))) for i in ("1", "2")]
        else:
            values = list(map(number, re.split(r"[,\s]+", get("points", "").strip())))
            if len(values) % 2 or len(values) < 4:
                raise ValueError(f"Invalid {kind} points")
            points = list(zip(values[::2], values[1::2]))
        arrow = "block" if get("data-arrow") == "end" else "none"
        style += ("edgeStyle=none;noEdgeStyle=1;rounded=0;startArrow=none;"
                  f"endArrow={arrow};endFill=1;endSize=6;")
        return bounds(points), style, points
    if min(box[2:]) <= 0:
        raise ValueError(f"Nonpositive {kind} dimensions")
    return box, style, []


def parse(svg):
    if re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet", svg, re.I):
        raise ValueError("External markup is unsupported")
    try:
        doc = ET.fromstring(svg)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid SVG XML: {exc}") from exc
    ids = set()
    for node in doc.iter():
        kind = node.tag = node.tag.removeprefix("{http://www.w3.org/2000/svg}")
        if kind not in FIELDS:
            raise ValueError(f"Unsupported SVG element: {kind}")
        allowed = FIELDS[kind].split() + ["id"]
        if kind in ("rect", "circle", "line", "polygon", "polyline"):
            allowed += PAINT.split()
        for key in node.attrib:
            if key not in allowed and not key.startswith("data-"):
                raise ValueError(f"Unsupported attribute on {kind}: {key}")
        if "id" in node.attrib or kind == "g":
            key = node.get("id", "")
            if not key.strip() or key in ids:
                raise ValueError(f"Missing or repeated SVG id: {key!r}")
            ids.add(key)
        if len(node) and kind not in ("svg", "g"):
            raise ValueError(f"Nested content in {kind}")
    view = tuple(map(number, doc.get("viewBox", "").split()))
    if doc.tag != "svg" or len(view) != 4 or view[:2] != (0, 0) or min(view[2:]) <= 0:
        raise ValueError("Expected an SVG with viewBox='0 0 WIDTH HEIGHT'")
    groups, boxes = {}, {}
    for group in doc:
        if group.tag in ("title", "desc"):
            continue
        if group.tag != "g":
            raise ValueError("Expected flat, named SVG groups")
        key = group.get("id")
        groups[key] = []
        corners = []
        tips = 0
        for node in group:
            if node.tag == "polygon" and node.get("data-arrow") == "tip" and tips:
                tips -= 1  # The preceding native connector already owns this arrowhead.
                continue
            if node.tag not in ("rect", "circle", "text", "line", "polyline"):
                raise ValueError(f"Unsupported group child: {node.tag}")
            box, style, points = primitive(node)
            if node.get("data-arrow"):
                if not points or node.get("data-arrow") != "end":
                    raise ValueError("Unsupported arrow markup")
                tips += 1
            if (key == "heading" and node.tag == "rect" and box == view
                    and node.get("fill", "").upper() == "#FFFFFF" and node.get("stroke", "none") == "none"):
                continue  # Use page background, so the legend can be moved independently.
            bound = "data-source" in node.attrib or "data-target" in node.attrib
            if bound and not points:
                raise ValueError("Bindings require a connector")
            groups[key].append((node, box, style, points, bound))
            if not bound:
                x, y, w, h = box
                corners.extend([(x, y), (x+w, y+h)])
        if corners:
            x, y, w, h = bounds(corners)
            boxes[key] = x, y, max(w, 1), max(h, 1)
    if not boxes:
        raise ValueError("No drawable modules")
    return view, groups, boxes


def vertex(root, key, parent, style, box, value=""):
    cell = ET.SubElement(root, "mxCell", id=key, parent=parent, style=style, value=value, vertex="1")
    ET.SubElement(cell, "mxGeometry", dict(zip(("x", "y", "width", "height"), map(fmt, box))),
                  **{"as": "geometry"})


def connector(root, key, parent, style, node, points, boxes, origin):
    attrs = {}
    for attr, prefix, (u, v) in (("source", "exit", points[0]), ("target", "entry", points[-1])):
        ref = node.get("data-" + attr)
        if ref is None:
            continue
        if ref not in boxes:
            raise ValueError(f"Unknown connector {attr}: {ref!r}")
        x, y, w, h = boxes[ref]
        attrs[attr] = "g-" + ref
        style += f"{prefix}X={fmt((u-x)/w)};{prefix}Y={fmt((v-y)/h)};{prefix}Perimeter=0;"
    cell = ET.SubElement(root, "mxCell", attrs, id=key, parent=parent, style=style, edge="1")
    geometry = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
    local = [dict(x=fmt(u-origin[0]), y=fmt(v-origin[1])) for u, v in points]
    ET.SubElement(geometry, "mxPoint", local[0], **{"as": "sourcePoint"})
    ET.SubElement(geometry, "mxPoint", local[-1], **{"as": "targetPoint"})
    if len(local) > 2:
        waypoints = ET.SubElement(geometry, "Array", {"as": "points"})
        for p in local[1:-1]:
            ET.SubElement(waypoints, "mxPoint", p)


def export_drawio(svg: str) -> str:
    """Return uncompressed .drawio XML, preserving module and connector order."""
    view, groups, boxes = parse(svg)
    file = ET.Element("mxfile", host="app.diagrams.net")
    diagram = ET.SubElement(file, "diagram", id="method", name="Method")
    model = ET.SubElement(diagram, "mxGraphModel", grid="0", page="1", pageScale="1",
                          pageWidth=fmt(view[2]), pageHeight=fmt(view[3]), background="#FFFFFF")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    for key, items in groups.items():
        if key in boxes:
            vertex(root, "g-" + key, "1", "group;", boxes[key])
        for node, (x, y, w, h), style, points, bound in items:
            # Bound edges live at layer level so either connected module can move.
            parent, origin = ("1", (0, 0)) if bound else ("g-" + key, boxes[key][:2])
            uid = f"n{len(root)}"
            if points:
                connector(root, uid, parent, style, node, points, boxes, origin)
            else:
                box = x-origin[0], y-origin[1], w, h
                vertex(root, uid, parent, style, box, node.text or "")
    ET.indent(file)
    return ET.tostring(file, encoding="unicode") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--force", action="store_true", help="replace an existing .drawio file")
    args = parser.parse_args()
    src, dst = args.input, args.output
    try:
        if src.suffix.lower() != ".svg" or dst.suffix.lower() != ".drawio":
            raise ValueError("Expected INPUT.svg OUTPUT.drawio")
        if dst.is_symlink() or (dst.exists() and dst.samefile(src)):
            raise ValueError("Refusing a symbolic link or input/output collision")
        result = export_drawio(src.read_text(encoding="utf-8-sig"))
        if args.force:
            # Replace the directory entry only after writing the complete XML.
            # A hard link to another diagram must not modify that other file.
            tmp = NamedTemporaryFile(dir=dst.parent, delete=False)
            try:
                with tmp:
                    tmp.write(result.encode("utf-8"))
                Path(tmp.name).replace(dst)
            finally:
                Path(tmp.name).unlink(missing_ok=True)
        else:
            with dst.open("x", encoding="utf-8", newline="\n") as out:
                out.write(result)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
