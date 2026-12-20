"""Export a grouped method SVG as one native, editable PowerPoint figure."""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

if __package__:
    from . import method_drawio, method_graph
else:
    import method_drawio
    import method_graph

P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
EMU = 12700
SITES = {"top": 0, "left": 1, "bottom": 2, "right": 3}


def require(condition, note):
    if not condition:
        raise ValueError(note)


def side(first, other):
    """Side of a module seen from the adjacent bend."""
    x, y = first
    u, v = other
    require((x == u) != (y == v), "Use nonzero horizontal or vertical segments")
    if y == v:
        return "right" if u > x else "left"
    return "bottom" if v > y else "top"


def port(x, y, direction, name, group):
    # The outside edge of a tiny transparent rectangle is exactly the SVG
    # endpoint. Each port travels with its group, including off-centre branches.
    u, v = {"right": (1, 0.5), "left": (0, 0.5), "top": (0.5, 0), "bottom": (0.5, 1)}[direction]
    return dict(
        name=name, group=group, geometry="rect", fill="none", stroke="none", bounds=[x - u, y - v, 1, 1]
    )


def prepare(svg, contract=None):
    view, groups, boxes = method_drawio.parse(svg)
    _, _, width, height = view
    require(
        72 <= width <= 4032 and 72 <= height <= 4032, "Use a viewBox between 72 and 4032 units per side"
    )
    root = ET.fromstring(svg)
    if contract is not None:
        method_graph.verify(contract, root)
    data = dict(width=width, height=height, parts=[], edges=[], notes=root.findtext("{*}desc", "").strip())
    serial = 0
    for group, entries in groups.items():
        for node, box, _, points, bound in entries:
            serial += 1
            g = node.get
            ink = g("stroke", "none")
            dashed = g("stroke-dasharray", "none") != "none"
            pen = dict(stroke=ink, weight=float(g("stroke-width", 1)), dashed=dashed)
            require(ink == "none" or 0 < pen["weight"] <= 1584, "Invalid line weight")
            if bound or g("data-arrow"):
                source, target = g("data-source"), g("data-target")
                require(
                    source in boxes and target in boxes and g("data-arrow") == "end",
                    "Every arrow needs two named modules and data-arrow='end'",
                )
                require(2 <= len(points) <= 4, "Support straight links or one/two right-angle bends")
                dirs = [side(p, q) for p, q in zip(points, points[1:])]
                require(
                    all((SITES[a] - SITES[b]) % 2 for a, b in zip(dirs, dirs[1:])),
                    "Remove collinear points in a connector",
                )
                require(len(dirs) < 3 or dirs[0] == dirs[2], "Route U-turns as separate links")
                require(
                    all(0 <= x <= width and 0 <= y <= height for x, y in points),
                    "Connector outside viewBox",
                )
                edge = dict(name=f"edge-{source}-{target}", points=points, **pen)
                edge["kind"] = {2: "straight", 3: "elbow2", 4: "elbow3"}[len(points)]
                ordinal = len(data["edges"]) + 1
                for key, mod, pos, near in [("from", source, 0, 1), ("to", target, -1, -2)]:
                    direction = side(points[pos], points[near])
                    edge[key + "Side"] = direction
                    edge[key] = f"port-{ordinal}-{key}"
                    data["parts"].append(port(*points[pos], direction, edge[key], mod))
                data["edges"].append(edge)
                continue
            require(
                not points or (len(points) == 2 and (box[2] == 0 or box[3] == 0) and max(box[2:]) > 0),
                "Only straight axis-aligned rules may be unbound",
            )
            fill = g("fill", "none" if points else "#000000")
            geom = {
                "line": "line",
                "polyline": "line",
                "rect": "rect",
                "circle": "ellipse",
                "text": "textbox",
            }[node.tag]
            part = dict(group=group, name=f"{group}-{serial}", bounds=box, geometry=geom, fill=fill, **pen)
            if geom == "rect" and float(g("rx", 0)):
                part.update(geometry="roundRect", radius=float(g("rx")))
            if node.tag == "text":
                x, y, w, h = box
                anchor = g("text-anchor", "start")
                align = {"start": "left", "middle": "center", "end": "right"}[anchor]
                pivot = float(g("x"))
                # Keep the label's anchor fixed. The text can extend beyond this
                # selection box without wrapping, as in the source SVG.
                room = {"middle": 2 * min(pivot, width - pivot), "start": width - pivot, "end": pivot}[
                    anchor
                ]
                w = min(w, room)
                left = pivot - {"middle": 0.5, "start": 0, "end": 1}[anchor] * w
                size = round(2 * float(g("font-size"))) / 2
                require(w > 0 and 1 <= size <= 400 and g("fill") != "none", "Invalid text position or size")
                part.update(
                    bounds=[left, y, w, h],
                    text=node.text,
                    color=fill,
                    fill="none",
                    family=g("font-family", "Arial").split(",")[0].strip(" '\""),
                    bold=g("font-weight") in ("bold", "700"),
                    align=align,
                    italic=g("font-style") == "italic",
                    size=size,
                )
            data["parts"].append(part)
    names = [p["name"] for p in data["parts"] + data["edges"]]
    require(
        len(set(names)) == len(names) and not set(names) & set(boxes),
        "Use unique module and connection names",
    )
    for part in data["parts"]:
        x, y, w, h = part["bounds"]
        require(
            0 <= x <= x + w <= width + 0.001 and 0 <= y <= y + h <= height + 0.001,
            "Shape outside viewBox: " + part["name"],
        )
    return data


def native_groups(data, flat, output):
    """Restore the SVG hierarchy. Keep PowerPoint's connector objects on the slide."""
    with ZipFile(flat) as source, ZipFile(output, "w") as dest:
        path = "ppt/slides/slide1.xml"
        root = ET.fromstring(source.read(path))
        tree = root.find(".//" + P + "spTree")
        objects = {}
        for shape in list(tree):
            if shape.tag in (P + "sp", P + "cxnSp"):
                name = shape.find(".//" + P + "cNvPr").get("name")
                objects[name] = shape
                tree.remove(shape)
        gid = max(int(obj.find(".//" + P + "cNvPr").get("id")) for obj in objects.values()) + 1
        bins = {}
        for part in data["parts"]:
            bins.setdefault(part["group"], []).append(part)
        for i, (name, items) in enumerate(bins.items()):
            group = ET.SubElement(tree, P + "grpSp")
            props = ET.SubElement(group, P + "nvGrpSpPr")
            ET.SubElement(props, P + "cNvPr", id=str(gid + i), name=name)
            ET.SubElement(props, P + "cNvGrpSpPr")
            ET.SubElement(props, P + "nvPr")
            transform = ET.SubElement(ET.SubElement(group, P + "grpSpPr"), A + "xfrm")
            coords = [v["bounds"] for v in items]
            x = min(b[0] for b in coords)
            y = min(b[1] for b in coords)
            w = max(1, max(b[0] + b[2] for b in coords) - x)
            h = max(1, max(b[1] + b[3] for b in coords) - y)
            for origin, extent in [("off", "ext"), ("chOff", "chExt")]:
                ET.SubElement(transform, A + origin, x=str(round(x * EMU)), y=str(round(y * EMU)))
                ET.SubElement(transform, A + extent, cx=str(round(w * EMU)), cy=str(round(h * EMU)))
            for item in items:
                obj = objects.pop(item["name"])
                for locks in obj.iter(A + "spLocks"):
                    locks.attrib.pop("noGrp", None)
                if item.get("text"):
                    obj.find(".//" + P + "cNvSpPr").set("txBox", "1")
                group.append(obj)
        for item in data["edges"]:
            obj = objects.pop(item["name"])
            fix_route(obj, item)
            tree.append(obj)
        require(not objects, "Unexpected ungrouped shapes in draft")
        for item in source.infolist():
            dest.writestr(
                item,
                ET.tostring(root, encoding="utf-8", xml_declaration=True)
                if item.filename == path
                else source.read(item),
            )


def fix_route(shape, item):
    """Use exact offsets even on short elbows where automatic routing adds a jog."""
    points = item["points"]
    sp = shape.find(P + "spPr")
    transform, geom = sp.find(A + "xfrm"), sp.find(A + "prstGeom")
    (x, y), (u, v) = points[0], points[-1]
    vertical = x == points[1][0] and len(points) > 2
    w, h = abs(u - x), abs(v - y)
    transform.clear()
    if vertical:
        transform.set("rot", "5400000")
        w, h = h, w
    if v < y if vertical else u < x:
        transform.set("flipH", "1")
    if u > x if vertical else v < y:
        transform.set("flipV", "1")
    ET.SubElement(
        transform, A + "off", x=str(round((x + u - w) * EMU / 2)), y=str(round((y + v - h) * EMU / 2))
    )
    ET.SubElement(transform, A + "ext", cx=str(round(w * EMU)), cy=str(round(h * EMU)))
    geom.clear()
    geom.set("prst", {2: "straightConnector1", 3: "bentConnector2", 4: "bentConnector3"}[len(points)])
    adjustments = ET.SubElement(geom, A + "avLst")
    if len(points) == 4:
        first = math.dist(points[0], points[1])
        ET.SubElement(adjustments, A + "gd", name="adj1", fmla=f"val {round(100000*first/w)}")


def validate(data, candidate):
    """Fail closed if a writer flattened, detached or omitted diagram objects."""
    with ZipFile(candidate) as z:
        require(z.testzip() is None, "Damaged PPTX")
        root = ET.fromstring(z.read("ppt/slides/slide1.xml"))
        require(not any(t.tag in (P + "pic", A + "blip") for t in root.iter()), "Picture fallback detected")
        require(
            Counter(t.text for t in root.iter(A + "t"))
            == Counter(t["text"] for t in data["parts"] if t.get("text")),
            "Changed text",
        )
        tags = list(root.iter(P + "cNvPr"))
        require(len({s.get("id") for s in tags}) == len(tags), "Duplicate PowerPoint IDs")
        objects = {s.get("name"): s.get("id") for s in tags}
        actual = {}
        for group in root.iter(P + "grpSp"):
            name = group.find(P + "nvGrpSpPr/" + P + "cNvPr").get("name")
            for child in group.findall(P + "sp"):
                actual[child.find(".//" + P + "cNvPr").get("name")] = name
        require(actual == {p["name"]: p["group"] for p in data["parts"]}, "Grouping changed")
        links = {c.find(".//" + P + "cNvPr").get("name"): c for c in root.iter(P + "cxnSp")}
        require(
            set(links) == {item["name"] for item in data["edges"]}
            and len(list(root.iter(P + "cxnSp"))) == len(data["edges"]),
            "Missing or duplicate connector",
        )
        for edge in data["edges"]:
            link = links[edge["name"]]
            for end, key in (("stCxn", "from"), ("endCxn", "to")):
                site = link.find(".//" + A + end)
                require(
                    site is not None
                    and site.get("id") == objects[edge[key]]
                    and int(site.get("idx")) == SITES[edge[key + "Side"]],
                    "Detached port on " + edge["name"],
                )
            tail = link.find(".//" + A + "tailEnd")
            require(tail is not None and tail.get("type") == "triangle", "Missing arrowhead")
            dash = link.find(".//" + A + "prstDash")
            require(
                dash is not None and (dash.get("val") != "solid") == edge["dashed"],
                "Incorrect connector style",
            )
        if data["notes"]:
            notes = ET.fromstring(z.read("ppt/notesSlides/notesSlide1.xml"))
            require(data["notes"] in "".join(notes.itertext()), "Lost source notes")
    return dict(
        groups=len(set(actual.values())), arrows=len(links), labels=sum("text" in p for p in data["parts"])
    )


def runtime():
    """Use the selected local runtime. No network requests or package installs."""
    env = os.environ.copy()
    default = Path.home() / ".cache/codex-runtimes/codex-primary-runtime" / "dependencies/node"
    node = default / "bin" / ("node.exe" if os.name == "nt" else "node")
    modules = env.get("RUNTIME_NODE_MODULES") or env.get("CODEX_PRIMARY_RUNTIME_NODE_MODULES")
    if modules:
        env["NODE_PATH"] = modules
    elif not env.get("NODE_PATH") and (default / "node_modules/@oai/artifact-tool").is_dir():
        env["NODE_PATH"] = str(default / "node_modules")
    executable = env.get("RUNTIME_NODE") or (str(node) if node.is_file() else shutil.which("node"))
    require(executable, "PowerPoint export needs Node.js and @oai/artifact-tool")
    return executable, env


def export(data, path, force=False):
    """Build and verify in a private directory on the destination filesystem."""
    require(path.suffix.lower() == ".pptx" and not path.is_symlink(), "Use a regular .pptx output")
    require(not path.exists() or (force and path.is_file()), "Output exists. Choose a new name or --force")
    executable, env = runtime()
    builder = Path(__file__).with_suffix(".mjs").resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        folder = Path(tmp).resolve()
        spec, flat, ppt = (folder / name for name in ("figure.json", "flat.pptx", "candidate.pptx"))
        spec.write_text(json.dumps(data, allow_nan=False), encoding="utf-8")
        for args in [("--check", builder), (builder, spec, flat)]:
            process = subprocess.run(
                [executable, *args],
                env=env,
                cwd=folder,
                timeout=90,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
            )
            if process.returncode != 0:
                if "Cannot find module '@oai/artifact-tool'" in process.stderr:
                    raise RuntimeError("Set NODE_PATH to the node_modules containing @oai/artifact-tool")
                raise RuntimeError(process.stderr[-1200:] or "Node builder failed")
        native_groups(data, flat, ppt)
        counts = validate(data, ppt)
        if force:
            os.replace(ppt, path)
        else:
            with path.open("xb") as fp:
                fp.write(ppt.read_bytes())
    return counts


def read_spec(p):
    def unique(items):
        require(len(dict(items)) == len(items), "Duplicate key in " + p.name)
        return dict(items)

    d = json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(d, dict) and isinstance(d.get("graph"), dict), "Expected a graph in " + p.name)
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Method JSON or flat, named method SVG")
    parser.add_argument("output", type=Path)
    parser.add_argument("--spec", type=Path, help="Check the SVG against this graph JSON")
    parser.add_argument("--force", action="store_true", help="Replace an existing PPTX after validation")
    args = parser.parse_args()
    try:
        src, dst = args.input, args.output
        for p in [src, args.spec]:
            if p is not None:
                require(
                    p.resolve() != dst.resolve() and not (dst.exists() and dst.samefile(p)),
                    "Output cannot replace an input",
                )
        if src.suffix.lower() == ".json":
            require(args.spec is None, "Use --spec only with SVG input")
            if __package__:
                from .draw import render
            else:
                from draw import render
            d = read_spec(src)
            require(d.get("style") == "method", "Use a method JSON or supply a named method SVG")
            data = prepare(render(d).decode("utf-8"), d["graph"])
        else:
            require(src.suffix.lower() == ".svg", "Expected a method SVG or JSON")
            graph = read_spec(args.spec)["graph"] if args.spec else None
            data = prepare(src.read_text(encoding="utf-8-sig"), graph)
        print(json.dumps(export(data, dst, args.force)))
    except (
        OSError,
        RuntimeError,
        TypeError,
        KeyError,
        AttributeError,
        ET.ParseError,
        ValueError,
        OverflowError,
        BadZipFile,
        subprocess.TimeoutExpired,
    ) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
