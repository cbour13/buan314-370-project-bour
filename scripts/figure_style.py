"""figure_style.py: the one figure style for the Arrival Gap project.

Every figure script loads it, so all figures look like one family in the
LaTeX report and the slides:

    import figure_style as fs
    fs.apply("report")                              # or "slide": the text sizes
    fig = plt.figure(figsize=(fs.REPORT_WIDTH, 4.4))
    top = fs.title(fig, "The analyst's finding")    # returns where it ends
    bottom = fs.note(fig, "Source: ... 8,760 hours.")
    ...  colour = fs.CATEGORY["any_cxl_div"][1].colour,  or  fs.gap_colour(x)
    ...  cmap, norm = fs.diverging_cmap(), fs.centred_norm(limit)
    fs.save(fig, fs.FIGURES / "name")               # name.png and name.pdf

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
- No white outlines around points or lines (for points: markeredgewidth=0).
  Each figure is checked in the saved image itself, enlarged, for marks that
  hide or break other marks: a line cut short at its dots, a gridline or
  line through a printed value, text over text.
- Every figure carries a title inside the image, at the top left, that states
  the analyst's finding in the analyst's words. One short note under the plot
  gives the source and the number of rows. Figures stay sparse: the LaTeX
  report and the slides explain them.
- Two sizes. "report": 6.5 inches wide, the text width of the LaTeX report;
  text at least 9 pt, axis labels 10 pt, title 12 pt; PNG at 300 dpi.
  "slide": 13.33 x 7.5 inches, a 16:9 slide; text at least 14 pt, axis labels
  16 pt, title 20 pt; PNG at 200 dpi. A report figure shown full width on a
  slide is enlarged about 2 times, so its 9 pt text shows at about 18 pt.
- Text is near-black (TEXT) or grey (TEXT_SECONDARY), never in a data colour.
- Numbers printed on bars or in cells are 85% of the text size (VALUE_SCALE):
  7.65 pt on a report figure, below the 9 pt of other text; the analyst's choice.
- Variables are named in plain words with their short labels (SHORT_LABEL),
  the same in every figure.

The colours
- Gap direction and the diverging scale share their two colours: red for
  fewer passengers than scheduled and for negative values, blue for more
  passengers than scheduled and for positive values. The diverging scale is
  red to light grey (at 0) to blue, its two arms matched in lightness so
  that equal sizes look equally strong. Hours with pax_gap exactly 0 are a
  neutral grey (GREY), darker than the scale's middle so it shows on white.
- Each category keeps one colour in every figure (CATEGORY below).
- Checked with the dataviz skill's validator (validate_palette.js, light
  mode, white surface, all pairs): the six category colours pass every hard
  check. Worst pair under colour-vision deficiency: Delta E 8.4 (green and
  red, protanopia; target 8); worst under normal vision: 15.2 (violet and
  blue; floor 15). Within each variable the two colours are 15.6 or more apart
  under every simulated deficiency. Aqua (2.54:1) and yellow (2.05:1) are
  pale against white, so marks in those colours always carry a visible label
  or legend.
- GREY, checked beside red and blue: Delta E 10.4 at worst (red, deuteranopia;
  target 8), 16.8 under normal vision (blue; floor 15), contrast 3.36:1 against
  white. The validator's chroma rule fails any grey by design (it has no hue),
  which is what a neutral category needs.
"""

import re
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

# Figure sizes (inches) and text sizes (points at the saved size)
REPORT_WIDTH = 6.5    # the LaTeX report's text width
SLIDE = (13.33, 7.5)  # a 16:9 slide
Size = namedtuple("Size", "text label title dpi")
SIZE = {"report": Size(text=9, label=10, title=12, dpi=300),
        "slide": Size(text=14, label=16, title=20, dpi=200)}
FONT_SIZE = SIZE["slide"].text  # the smallest text on a slide-size figure
MARGIN = 0.15         # inches between the image edge and the title or note
VALUE_SCALE = 0.85    # numbers printed on bars or in cells, as a share of the text size
FONTS = ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"]  # first one installed is used

# The six category colours (dataviz reference palette steps), and the neutral grey
RED = "#ef4245"     # fewer than scheduled; negative values (diverging red arm, middle step)
BLUE = "#338ced"    # more than scheduled; positive values (diverging blue arm, middle step)
AQUA = "#00b894"
VIOLET = "#6a4ce2"
YELLOW = "#f2a600"
GREEN = "#008a17"
GREY = "#8c8c8c"    # pax_gap exactly 0

Category = namedtuple("Category", "label colour")
CATEGORY = {
    "gap_direction": {
        "fewer": Category("Fewer passengers than scheduled", RED),
        "zero": Category("As many passengers as scheduled", GREY),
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
    "gap_direction": "Gap direction (pax_gap below 0, exactly 0, above 0)",
    "any_cxl_div": "Any flight scheduled in the hour cancelled or diverted (any_cxl_div)",
    "flight_cut_day": "Flight-cut day",
}

# Short labels in plain words, the analyst's wording, used in every figure.
# Variables known only after the hour carry a dagger; the figure's note says what it means.
SHORT_LABEL = {
    "pax_gap": "Passenger gap",
    "any_cxl_div": "Any cancellation or diversion",
    "scheduled_flights": "Scheduled flights",
    "est_sched_pax": "Scheduled passengers",
    "departed_by_decision": "Flights departed, 2 hours ahead",
    "overdue_at_decision": "Flights overdue, 2 hours ahead",
    "projected_shift": "Projected passenger shift",
    "holiday": "Federal holiday",
    "landed_flights": "Landed flights",
    "est_landed_pax": "Landed passengers",
}
KNOWN_AFTER = {"landed_flights", "est_landed_pax"}  # known only after the hour
DAGGER = "\u2020"


def short_label(var):
    """A variable's short label, with the dagger if it is known only after the hour."""
    return SHORT_LABEL[var] + (f" {DAGGER}" if var in KNOWN_AFTER else "")


# Diverging scale: position from 0 (most negative) to 1 (most positive), colour.
# Blue steps 200/400/700 of the dataviz reference palette; the red steps match
# them in OKLab lightness (0.82, 0.64, 0.37). The middle steps are RED and BLUE.
DIVERGING = [(0.0, "#7d0010"), (1 / 6, RED), (2 / 6, "#ffaaa3"), (0.5, "#efefef"),
             (4 / 6, "#9dc8f7"), (5 / 6, BLUE), (1.0, "#0e3d7e")]
assert dict((c, p) for p, c in DIVERGING)[RED] == 1 / 6 and dict((c, p) for p, c in DIVERGING)[BLUE] == 5 / 6

_size = SIZE["slide"]  # set by apply()


def apply(size="slide"):
    """Set the project style, at the "report" or "slide" text sizes, for every figure drawn after this call."""
    global _size
    _size = SIZE[size]
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": "sans-serif", "font.sans-serif": FONTS,
        "font.size": _size.text, "axes.labelsize": _size.label, "axes.titlesize": _size.label,
        "xtick.labelsize": _size.text, "ytick.labelsize": _size.text, "legend.fontsize": _size.text,
        "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT, "ytick.color": TEXT,
        "axes.edgecolor": AXIS, "axes.linewidth": 1.0,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.color": GRID, "grid.linewidth": 1.0 if size == "slide" else 0.6, "grid.linestyle": "-",
        "xtick.major.size": 0, "ytick.major.size": 0,
        "legend.frameon": False, "axes.unicode_minus": True,
        "lines.linewidth": 2.0, "patch.linewidth": 0,
        "savefig.dpi": _size.dpi, "figure.dpi": 100,
        "pdf.fonttype": 42,  # keep text as text in the PDF
    })


def gap_colour(x):
    """The gap-direction colour of a pax_gap value (or of a mean of it): red below 0, grey at 0, blue above."""
    key = "fewer" if x < 0 else "more" if x > 0 else "zero"
    return CATEGORY["gap_direction"][key].colour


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


def edges(fig, artist):
    """Bottom and top of a drawn artist, as fractions of the figure height."""
    box = artist.get_window_extent(fig.canvas.get_renderer())
    h = fig.get_size_inches()[1] * fig.dpi
    return box.y0 / h, box.y1 / h


def text_width(fig, s, **kw):
    """Width of a line of text in inches, in the given font."""
    probe = fig.text(0, 0, s, **kw)
    wide = probe.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi
    probe.remove()
    return wide


def wrap_balanced(fig, text, width, **kw):
    """Text wider than `width` inches, broken at the space that gives two lines of most equal width."""
    if text_width(fig, text, **kw) <= width:
        return text
    words = text.split(" ")
    cut = min(range(1, len(words)), key=lambda i: max(text_width(fig, " ".join(words[:i]), **kw),
                                                      text_width(fig, " ".join(words[i:]), **kw)))
    return " ".join(words[:cut]) + "\n" + " ".join(words[cut:])


def wrap(fig, text, width, breaks=("; ",), **kw):
    """Break text at spaces into lines no wider than `width` inches in the given font.

    A clock time such as "11 p.m." is never split. Text that needs two lines
    breaks after the first of `breaks` it holds (a semicolon; titles also try
    the first comma) when both halves fit on a line.
    """
    text = re.sub(r"(\d) ([ap]\.m\.)", "\\1\u00a0\\2", text)  # non-breaking space

    def fits(s):
        return text_width(fig, s, **kw) <= width

    for sep in breaks:
        if sep in text and not fits(text):
            first, rest = text.split(sep, 1)
            if fits(first + sep[0]) and fits(rest):
                return f"{first}{sep[0]}\n{rest}"
    lines, line = [], ""
    for word in text.split(" "):
        trial = f"{line} {word}".strip()
        if not fits(trial) and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return "\n".join(lines + [line])


def title(fig, text):
    """The finding, at the top left inside the image. Returns its bottom edge (figure fraction)."""
    w, h = fig.get_size_inches()
    kw = dict(fontsize=_size.title, weight="bold")
    t = fig.text(MARGIN / w, 1 - MARGIN / h, wrap(fig, text, w - 2 * MARGIN, breaks=("; ", ", "), **kw),
                 ha="left", va="top", color=TEXT, linespacing=1.15, **kw)
    return edges(fig, t)[0]


def note(fig, text):
    """Source and number of rows, at the bottom left inside the image; a newline starts a new line.
    Returns its top edge (figure fraction)."""
    w, h = fig.get_size_inches()
    lines = "\n".join(wrap(fig, part, w - 2 * MARGIN, fontsize=_size.text) for part in text.split("\n"))
    t = fig.text(MARGIN / w, MARGIN / h, lines,
                 ha="left", va="bottom", fontsize=_size.text, color=TEXT_SECONDARY, linespacing=1.15)
    return edges(fig, t)[1]


def save(fig, stem):
    """Save a figure as stem.png and stem.pdf, the same on every run, and close it."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".png"), dpi=_size.dpi, metadata={"Software": None})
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
    names = {("gap_direction", "fewer"): "gap-fewer", ("gap_direction", "zero"): "gap-zero",
             ("gap_direction", "more"): "gap-more",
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
    apply("slide")
    fig = plt.figure(figsize=SLIDE)
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94])
    ax.set_xlim(0, 13.33)
    ax.set_ylim(7.5, 0)
    ax.axis("off")
    y = 0.45
    for var, cats in CATEGORY.items():
        ax.text(0.2, y, VARIABLE_TITLE[var], fontsize=SIZE["slide"].label, weight="bold", va="center")
        y += 0.6
        step = 12.93 / len(cats)
        for i, cat in enumerate(cats.values()):
            x0 = 0.2 + i * step
            ax.add_patch(FancyBboxPatch((x0, y - 0.22), 0.65, 0.44, boxstyle="round,pad=0,rounding_size=0.06",
                                        facecolor=cat.colour, linewidth=0))
            ax.text(x0 + 0.8, y - 0.12, cat.label, va="center")
            ax.text(x0 + 0.8, y + 0.18, cat.colour, va="center", color=TEXT_SECONDARY)
        y += 0.9
    ax.text(0.2, y, "Diverging scale, centred on 0 (correlations; the 168-hour pax_gap heat map)",
            fontsize=SIZE["slide"].label, weight="bold", va="center")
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
