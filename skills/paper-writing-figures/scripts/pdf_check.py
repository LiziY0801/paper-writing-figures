"""Optional checks on the PDF bytes that Chromium actually printed."""
from collections import Counter
import unicodedata
import xml.etree.ElementTree as ET


def _glyphs(s):
    # A multi-font label may be split and reordered by a PDF producer.
    return Counter(''.join(unicodedata.normalize("NFKC", s).split()))


def _axis_strokes(paths):
    """Horizontal/vertical strokes include wide Matplotlib bars and thin ticks."""
    for path in paths:
        if not path.get("stroke_opacity") or not path.get("width"):
            continue
        # Don't infer solid spans from unpainted dash gaps.
        if (path.get("dashes") or "[]").replace(" ", "").split("]")[0] != "[":
            continue
        w = path["width"]/2
        for item in path["items"]:
            if item[0] != "l":
                continue
            a, b = item[1:3]
            if a.x == b.x and a.y != b.y:
                yield a.x-w, min(a.y, b.y), a.x+w, max(a.y, b.y), path["seqno"]
            elif a.y == b.y and a.x != b.x:
                yield min(a.x, b.x), a.y-w, max(a.x, b.x), a.y+w, path["seqno"]


def _check_page(page, svg, width, height, warnings):
    box = page.rect
    if abs(box.width-width) > .8 or abs(box.height-height) > .8:
        warnings.append(dict(type="pdf-page-size", expected=[width, height]))
    images = len(page.get_image_info())
    if images:
        warnings.append(dict(type="pdf-image", count=images))
    text = page.get_text()
    traces = [s for s in page.get_texttrace() if s["type"] != 3 and s["opacity"] > 0 and s["chars"]]
    if not text.strip() or not traces:
        warnings.append(dict(type="pdf-no-live-text"))
    source = ET.fromstring(svg)
    expected = ''.join(''.join(n.itertext()) for n in source.findall(".//{*}text"))
    missing = _glyphs(expected) - _glyphs(text)
    if missing:
        warnings.append(dict(type="pdf-missing-glyphs", counts=dict(missing)))
    if any(c[1] == 0 for s in traces for c in s["chars"]):
        warnings.append(dict(type="pdf-unmapped-glyph"))
    minimum = min((s["size"] for s in traces), default=None)
    if minimum is not None and minimum < 6.98:
        warnings.append(dict(type="pdf-small-type", pt=round(minimum, 2)))

    # Check the printed coordinates separately: font fallback and print scaling
    # can change the label positions. Curves and arrowheads are checked in SVG.
    paths = page.get_drawings()
    strokes = list(_axis_strokes(paths))
    for span in traces:
        glyphs = [c for c in span["chars"] if not chr(c[0]).isspace()]
        if not glyphs:
            continue
        title = ''.join(chr(c[0]) for c in span["chars"])
        if any(max(-x, -y, x2-box.width, y2-box.height) > .5
               for x, y, x2, y2 in (c[3] for c in glyphs)):
            warnings.append(dict(type="pdf-text-bounds", title=title))
        for left, top, right, bottom, seq in strokes:
            if any(min(x2-.25, right)-max(x+.25, left) > .12 and
                   min(y2-(y2-y)*.16, bottom)-max(y+(y2-y)*.16, top) > .12
                   for x, y, x2, y2 in (c[3] for c in glyphs)):
                warnings.append(dict(type="pdf-text-stroke", title=title, path=seq))
                break
    # Chromium rounds the MediaBox by a fraction of a PDF point.
    for path in paths:
        x, y, x2, y2 = path["rect"]
        if max(-x, -y, x2-box.width, y2-box.height) > .8:
            warnings.append(dict(type="pdf-mark-bounds", path=path["seqno"]))
    return dict(width_pt=round(box.width, 3), height_pt=round(box.height, 3),
                text_spans=len(traces), min_pt=round(minimum, 3) if minimum is not None else None,
                images=images, paths=len(paths))


def inspect_pdf(path, width, height, svg):
    """Skip the optional inspection explicitly. Do not present it as a pass."""
    try:
        import pymupdf
    except ImportError:
        return {"status": "skipped", "reason": "Install PyMuPDF >=1.24.3 to inspect PDF output"}
    warnings = []
    with pymupdf.open(path) as doc:
        result = {"status": "checked", "pages": len(doc), "warnings": warnings}
        if len(doc) != 1:
            warnings.append(dict(type="pdf-page-count", count=len(doc)))
        if len(doc):
            result.update(_check_page(doc[0], svg, width, height, warnings))
    return result
