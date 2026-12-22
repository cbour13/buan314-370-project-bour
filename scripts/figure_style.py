"""figure_style.py: the one figure style for the Arrival Gap project.

Every figure script loads it, so all figures look like one family in the
LaTeX report and the slides:

    import figure_style as fs
    fs.apply()                                    # the style below
    fig = plt.figure(figsize=fs.SLIDE)
    ...  colour = fs.CATEGORY["any_cxl_div"][1].colour
    ...  cmap, norm = fs.diverging_cmap(), fs.centred_norm(limit)
    fs.save(fig, fs.FIGURES / "name")             # name.png and name.pdf

Run on its own,   python3 scripts/figure_style.py,   it writes two files and
nothing else, and uses no data:
- output/figures/figure_colours.css: the same colours as CSS variables, for
  the HTML report. That report keeps its CSS inside the page, so copy the
  block into its <style>; rerunning this script rewrites the file.
- output/figures/palette_sample.png and .pdf: every category in its colour,
  and the diverging scale.

The style
- White background; light horizontal gridlines behind the data; no grey plot
  background, no box around the plot, no 3-D effects.
- Text is at least 14 pt at the saved size. The standard size is a 16:9 slide,
  13.33 x 7.5 inches, so a figure placed at full slide width keeps 14 pt.
- Figures carry no title inside the image: the LaTeX caption, the HTML caption
  or the slide title names them. Notes the figure needs (left-out variables,
  coding, counts) go inside the image, under the plot, so they travel with it.
- Text is near-black (TEXT) or grey (TEXT_SECONDARY), never in a data colour.

The colours
- Gap direction and the diverging scale share their two colours: red for
  fewer passengers than scheduled and for negative values, blue for more
  passengers than scheduled and for positive values. The diverging scale is
  red to neutral grey (at 0) to blue, its two arms matched in lightness so
  that equal sizes look equally strong.
- Each category keeps one colour in every figure (CATEGORY below).
- Checked with the dataviz skill's validator (validate_palette.js, light
  mode, white surface, all pairs): the six category colours pass every hard
  check. Worst pair under colour-vision deficiency: Delta E 8.4 (green and
  red, protanopia; target 8); worst under normal vision: 15.2 (violet and
  blue; floor 15). Within each variable the two colours are 15.6 or more apart
  under every simulated deficiency. Aqua (2.54:1) and yellow (2.05:1) are
  pale against white, so marks in those colours always carry a visible label
  or legend.
"""

from collections import namedtuple
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw to files only; no window
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "output" / "figures"

# Surfaces and text
SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e5e5e5"
AXIS = "#9c9c9c"

# Text sizes in points at the saved size, and the standard figure size
FONT_SIZE = 14        # the smallest text in any figure
LABEL_SIZE = 16       # axis titles
SLIDE = (13.33, 7.5)  # inches, a 16:9 slide
DPI = 200
FONTS = ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"]  # first one installed is used

# The six category colours (dataviz reference palette steps)
RED = "#ef4245"     # fewer than scheduled; negative values (diverging red arm, middle step)
BLUE = "#338ced"    # more than scheduled; positive values (diverging blue arm, middle step)
AQUA = "#00b894"
VIOLET = "#6a4ce2"
YELLOW = "#f2a600"
GREEN = "#008a17"

Category = namedtuple("Category", "label colour")
CATEGORY = {
    "gap_direction": {
        "fewer": Category("Fewer passengers than scheduled", RED),
        "more": Category("More passengers than scheduled", BLUE),
    },
    "any_cxl_div": {
        0: Category("No cancellation or diversion", AQUA),
        1: Category("At least one cancellation or diversion", VIOLET),
    },
    "flight_cut_day": {
        "cut": Category("7 to 16 November 2025 (FAA flight-cut days)", YELLOW),
        "other": Category("Other days", GREEN),
    },
}
VARIABLE_TITLE = {
    "gap_direction": "Gap direction (pax_gap below or above 0)",
    "any_cxl_div": "Any flight scheduled in the hour cancelled or diverted (any_cxl_div)",
    "flight_cut_day": "Flight-cut day",
}

# Diverging scale: position from 0 (most negative) to 1 (most positive), colour.
# Blue steps 200/400/700 of the dataviz reference palette; the red steps match
# them in OKLab lightness (0.82, 0.64, 0.37). The middle steps are RED and BLUE.
DIVERGING = [(0.0, "#7d0010"), (1 / 6, RED), (2 / 6, "#ffaaa3"), (0.5, "#efefef"),
             (4 / 6, "#9dc8f7"), (5 / 6, BLUE), (1.0, "#0e3d7e")]
assert dict((c, p) for p, c in DIVERGING)[RED] == 1 / 6 and dict((c, p) for p, c in DIVERGING)[BLUE] == 5 / 6


def apply():
    """Set the project style for every figure drawn after this call."""
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": "sans-serif", "font.sans-serif": FONTS,
        "font.size": FONT_SIZE, "axes.labelsize": LABEL_SIZE, "axes.titlesize": LABEL_SIZE,
        "xtick.labelsize": FONT_SIZE, "ytick.labelsize": FONT_SIZE, "legend.fontsize": FONT_SIZE,
        "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT, "ytick.color": TEXT,
        "axes.edgecolor": AXIS, "axes.linewidth": 1.0,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.color": GRID, "grid.linewidth": 1.0, "grid.linestyle": "-",
        "xtick.major.size": 0, "ytick.major.size": 0,
        "legend.frameon": False, "axes.unicode_minus": True,
        "lines.linewidth": 2.0, "patch.linewidth": 0,
        "savefig.dpi": DPI, "figure.dpi": 100,
        "pdf.fonttype": 42,  # keep text as text in the PDF
    })


def diverging_cmap():
    """The red-grey-blue scale; use with centred_norm so that 0 is the grey middle."""
    return LinearSegmentedColormap.from_list("arrival_gap_diverging", DIVERGING)


def centred_norm(limit):
    """A scale from -limit to +limit, so that 0 sits at the grey middle."""
    return Normalize(vmin=-abs(limit), vmax=abs(limit))


def text_on(rgb):
    """TEXT or white, whichever contrasts more with a fill colour (WCAG relative luminance)."""
    def lum(c):
        lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in to_rgb(c)]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    bg = lum(rgb)
    dark = (bg + 0.05) / (lum(TEXT) + 0.05)
    light = 1.05 / (bg + 0.05)
    return TEXT if dark >= light else "#ffffff"


def minus(x, fmt):
    """A number with a true minus sign."""
    return format(x, fmt).replace("-", "\u2212")


def save(fig, stem):
    """Save a figure as stem.png and stem.pdf, the same on every run, and close it."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".png"), dpi=DPI, metadata={"Software": None})
    fig.savefig(stem.with_suffix(".pdf"), metadata={"Creator": None, "Producer": None,
                                                   "CreationDate": None})
    plt.close(fig)


def write_css(path=FIGURES / "figure_colours.css"):
    """The same colours as CSS custom properties, for the HTML report."""
    lines = ["/* figure_colours.css: written by scripts/figure_style.py; do not edit by hand.",
             "   The HTML report keeps its CSS inside the page: copy this :root block into",
             "   its <style>. Rerunning figure_style.py rewrites this file. */",
             ":root {",
             f"  --surface: {SURFACE};",
             f"  --text: {TEXT};",
             f"  --text-secondary: {TEXT_SECONDARY};",
             f"  --grid: {GRID};",
             f"  --axis: {AXIS};",
             f"  --font-family: {', '.join(chr(34) + f + chr(34) if ' ' in f else f for f in FONTS[:-1])}, sans-serif;",
             f"  --font-size-min: {FONT_SIZE}pt;"]
    names = {("gap_direction", "fewer"): "gap-fewer", ("gap_direction", "more"): "gap-more",
             ("any_cxl_div", 0): "cxl-none", ("any_cxl_div", 1): "cxl-any",
             ("flight_cut_day", "cut"): "cut-day", ("flight_cut_day", "other"): "cut-other"}
    for (var, key), css in names.items():
        c = CATEGORY[var][key]
        lines.append(f"  --{css}: {c.colour};  /* {c.label} */")
    for i, (pos, colour) in enumerate(DIVERGING):
        lines.append(f"  --diverging-{i}: {colour};  /* position {pos:.4f} on the scale: "
                     f"0 = most negative, 0.5 = zero, 1 = most positive */")
    lines.append("}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def sample_figure(stem=FIGURES / "palette_sample"):
    """Every category in its colour, and the diverging scale. No data."""
    apply()
    fig = plt.figure(figsize=SLIDE)
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94])
    ax.set_xlim(0, 13.33)
    ax.set_ylim(7.5, 0)
    ax.axis("off")
    y = 0.45
    for var, cats in CATEGORY.items():
        ax.text(0.2, y, VARIABLE_TITLE[var], fontsize=LABEL_SIZE, weight="bold", va="center")
        y += 0.55
        for x0, cat in zip((0.2, 6.75), cats.values()):
            ax.add_patch(FancyBboxPatch((x0, y - 0.22), 0.9, 0.44, boxstyle="round,pad=0,rounding_size=0.06",
                                        facecolor=cat.colour, linewidth=0))
            ax.text(x0 + 1.1, y, f"{cat.label}  ({cat.colour})", va="center")
        y += 0.85
    ax.text(0.2, y, "Diverging scale, centred on 0 (correlations; the 168-hour pax_gap heat map)",
            fontsize=LABEL_SIZE, weight="bold", va="center")
    y += 0.6
    cmap = diverging_cmap()
    steps = 400
    for i in range(steps):
        ax.add_patch(plt.Rectangle((0.2 + 12.0 * i / steps, y - 0.25), 12.0 / steps + 0.002, 0.5,
                                   facecolor=cmap(i / (steps - 1)), linewidth=0))
    for pos, colour in DIVERGING:
        x = 0.2 + 12.0 * pos
        ax.plot([x, x], [y + 0.27, y + 0.4], color=TEXT_SECONDARY, linewidth=1)
        ax.text(x, y + 0.62, colour, ha="center", va="center", color=TEXT_SECONDARY)
    ax.text(0.2, y + 1.05, "Negative; fewer passengers than scheduled", ha="left", va="center")
    ax.text(6.2, y + 1.05, "0", ha="center", va="center")
    ax.text(12.2, y + 1.05, "Positive; more passengers than scheduled", ha="right", va="center")
    save(fig, stem)
    return stem


if __name__ == "__main__":
    print("wrote", write_css().relative_to(ROOT))
    print("wrote", sample_figure().relative_to(ROOT), "(.png and .pdf)")
