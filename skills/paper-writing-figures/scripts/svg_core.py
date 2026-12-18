"""Small dependency-free SVG primitives. Two drawing units equal one PDF point."""
import unicodedata
import xml.etree.ElementTree as ET

INK, GREY, LINE, FOG = "#222A31", "#424E59", "#AEBCC6", "#F0F4F6"
BLUE, PALE, TEAL, GREEN = "#385F80", "#E6F0F7", "#15695F", "#DEF0EB"
RUST, WARM = "#99512D", "#F7E9DF"
WHITE = "#FFFFFF"


def _rgb(value):
    return tuple(int(value[j:j+2], 16) for j in (1, 3, 5))


def luminance(color):
    rgb = [v / 255 for v in _rgb(color)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb]
    return sum(a * b for a, b in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    low, high = sorted([luminance(a), luminance(b)])
    return (high + .05) / (low + .05)


class _Ramp(str):
    """Preserve the semantic endpoint of a shade when switching palettes."""


def blend(color, factor):
    need(0 <= factor <= 1, "A shade must be in [0, 1]")
    factor = round(factor, 2)
    shade = _Ramp("#" + "".join(f"{round(255 + (v-255) * factor):02X}" for v in _rgb(color)))
    shade.endpoint, shade.factor = color, factor
    return shade


class _OnColor(str):
    """The text color depends on the background of this cell."""


def on_color(fill):
    dark = INK if contrast(INK, fill) >= 4.5 else "#000000"
    text = _OnColor(max((dark, WHITE), key=lambda v: contrast(v, fill)))
    text.background = fill
    return text


def need(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    need(isinstance(value, str) and value.strip(), "Expected a nonempty label")
    need(all(c.isprintable() for c in value), "Use printable, single-line labels")
    return value.strip()


def strings(items, n):
    need(isinstance(items, list) and len(items) == n, f"Expected {n} labels")
    return list(map(label, items))


def element(parent, tag, **attributes):
    # Retain str subclasses until the optional palette pass. XML contains plain hex values.
    return ET.SubElement(parent, tag, {k.replace("_", "-"): v if isinstance(v, str) else str(v)
                                       for k, v in attributes.items()})


HAND = ("Comic Sans MS, Comic Sans, Comic Neue, Chalkboard SE, Segoe Print, "
        "Arial, Helvetica, sans-serif")


class Canvas:
    def __init__(self, data, height, width=972, heading=True):
        title, context = label(data["title"]), label(data["context"])
        need(type(data["demo"]) is bool, "demo must be true or false")
        self.root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg", "width": f"{width / 2:g}pt",
            "height": f"{height / 2:g}pt", "viewBox": f"0 0 {width} {height}",
            "role": "img", "aria-labelledby": "title description"})
        element(self.root, "title", id="title").text = title
        element(self.root, "desc", id="description").text = (
            ("Synthetic example. " if data["demo"] else "") + context
            + (" " + label(data["source"]) if "source" in data else ""))
        self.mixed = data.get("typography") == "mixed"
        self.group("heading")
        self.rect(0, 0, width, height, WHITE)
        if not heading:
            return
        self.text(12, 23, title, 20, INK, bold=True, width=590)
        suffix = "   /   Synthetic example" if data["demo"] else ""
        self.text(960, 23, context + suffix, 15, GREY, "end", width=341)
        self.line(12, 44, 960, 44, GREY, 1.5)

    def group(self, key):
        self.g = element(self.root, "g", id=key)

    def text(self, x, y, s, size=16, color=INK, anchor="start", bold=False, width=None,
             font="Arial, Helvetica, sans-serif"):
        s = label(s)
        if width:
            # Reserve full advance for wide characters. Exact font metrics depend on the editor.
            units = sum(1.02 if unicodedata.east_asian_width(c) in "WF" or c in "MW@%Q"
                        else .32 if c in " iI.fjlr:,-()" else .74 if c.isupper() else .58 for c in s)
            if "monospace" in font:
                units = sum(1.02 if unicodedata.east_asian_width(ch) in "WF" else .61 for ch in s)
            size = min(size, int(width / max(units, .1)))
            need(size >= 14, f"Shorten this label or adapt the layout: {s!r}")
        t = element(self.g, "text", x=x, y=round(y + size * .34, 2), fill=color,
                    font_family=font, font_size=size,
                    text_anchor=anchor, font_weight="bold" if bold else "normal")
        t.text = s

    def note(self, x, y, s, size=16, color=INK, anchor="start", bold=False, width=None):
        """Mark short, verbal annotations at the call site. Leave measurements in the base face."""
        self.text(x, y, s, size, color, anchor, bold, width)
        if self.mixed and any(ch.isalpha() for ch in s):
            self.g[-1].set("font-family", HAND)
            self.g[-1].set("data-role", "annotation")

    def rect(self, x, y, w, h, fill=WHITE, stroke="none", r=0):
        element(self.g, "rect", x=x, y=y, width=w, height=h, rx=r, fill=fill,
                stroke=stroke, stroke_width=1.4)

    def line(self, x, y, xx, yy, color=GREY, weight=1.5, dash=False):
        element(self.g, "line", x1=x, y1=y, x2=xx, y2=yy, stroke=color,
                stroke_width=weight, stroke_dasharray="5 4" if dash else "none")

    def dot(self, x, y, r, fill=BLUE, stroke="none"):
        element(self.g, "circle", cx=x, cy=y, r=r, fill=fill, stroke=stroke, stroke_width=1.6)

    def arrow(self, x, y, end, color=GREY):
        self.line(x, y, end-7, y, color, 2)
        element(self.g, "polygon", points=f"{end},{y} {end-8},{y-4.3} {end-8},{y+4.3}", fill=color)

    def path(self, d, color, weight=1.8):
        element(self.g, "path", d=d, stroke=color, stroke_width=weight, fill="none",
                stroke_linecap="round", stroke_linejoin="round")
