"""Shared matplotlib helpers: palette, India choropleth, squarified treemap."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import phonepe as P  # noqa: E402

IMG = P.ROOT / "images"
IMG.mkdir(exist_ok=True)

C_P2P, C_RETAIL, C_UTIL = "#7b6bd6", "#1f9e89", "#f2a33a"
C_INK, C_GREY, C_ACCENT, C_POS, C_NEG = "#1f2937", "#6b7280", "#d1495b", "#1f9e89", "#e07a1f"
C_NE = "#4c3fa3"

plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#9ca3af",
    "axes.labelcolor": C_INK, "text.color": C_INK, "xtick.color": C_INK, "ytick.color": C_INK,
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white",
    "axes.grid": True, "grid.color": "#e5e7eb", "grid.linewidth": 0.8, "axes.axisbelow": True,
})

SOURCE = "Source: PhonePe Pulse (CDLA-Permissive-2.0), 2018 Q1 - 2026 Q2. Value = sum of district transaction amounts."
_GJ = P.geojson()


def save(fig, name, source=True):
    if source:
        fig.text(0.01, -0.01, SOURCE, fontsize=8, color=C_GREY, ha="left", va="top")
    fig.savefig(IMG / name, metadata={"Author": "KyRo7777", "Software": None})
    plt.close(fig)
    print("saved", name)


def draw_map(ax, values, cmap, norm, edge="white"):
    """Filled India state map. values: {GeoJSON state name: number}."""
    patches, vals = [], []
    for f in _GJ["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        v = values.get(f["properties"]["ST_NM"], np.nan)
        for poly in polys:
            patches.append(Polygon(np.array(poly[0]), closed=True))
            vals.append(v)
    cm = plt.get_cmap(cmap).copy()
    cm.set_bad("#e5e7eb")
    pc = PatchCollection(patches, edgecolor=edge, linewidth=0.5, cmap=cm, norm=norm)
    pc.set_array(np.ma.masked_invalid(np.array(vals, dtype=float)))
    ax.add_collection(pc)
    ax.set_xlim(66.5, 98.5)
    ax.set_ylim(6, 37.5)
    ax.set_aspect(1.12)
    ax.axis("off")
    ax.grid(False)
    return pc


def squarify(values, x, y, w, h):
    """Squarified treemap layout for values sorted in descending order. Returns (x, y, w, h) per value."""
    total = float(sum(values))
    vals = [v * w * h / total for v in values]
    rects, row = [], []

    def worst(r, side):
        s = sum(r)
        return max(max(side * side * a / (s * s), s * s / (side * side * a)) for a in r)

    def lay(r, x, y, w, h):
        s = sum(r)
        out = []
        if w >= h:
            cw, yy = s / h, y
            for a in r:
                out.append((x, yy, cw, a / cw))
                yy += a / cw
            return out, (x + cw, y, w - cw, h)
        rh, xx = s / w, x
        for a in r:
            out.append((xx, y, a / rh, rh))
            xx += a / rh
        return out, (x, y + rh, w, h - rh)

    i = 0
    while i < len(vals):
        side = min(w, h)
        if not row or worst(row + [vals[i]], side) <= worst(row, side):
            row.append(vals[i])
            i += 1
        else:
            out, (x, y, w, h) = lay(row, x, y, w, h)
            rects += out
            row = []
    if row:
        out, _ = lay(row, x, y, w, h)
        rects += out
    return rects
