"""Schematic of the perp scoring rule for a one-part edit ("right of the anchor"), figures4papers style.

Regenerate:  uv run --no-project --with matplotlib --with numpy python figs/plot_perp_rule.py
Schematic only: box positions are illustrative, not data. The rule drawn is harness/score.py `holds()`
with PERP on, m = 0, k = 1 (the study's primary setting). Each panel is checked by the same three conditions
in code below, so a panel's verdict cannot disagree with the rule.
"""

import os

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = {"blue_main": "#0F4D92", "red_strong": "#B64342", "anchor": "#2E8B57", "band": "#DDF3DE",
     "grey_dark": "#4D4D4D", "grey_mid": "#767676"}
plt.rcParams.update({
    "font.family": ["Nimbus Sans", "Helvetica", "Liberation Sans", "Arial", "DejaVu Sans"],
    "font.size": 8.5, "svg.fonttype": "none", "pdf.fonttype": 42,
})

M_, K_ = 0.0, 1.0
A = (5.0, 6.0, 11.0, 12.0)                     # anchor box (x0, y0, x1, y1), e.g. the window


def centre(b):
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def checks(B, A):
    """The three conditions of the perp rule for 'right of' (harness/score.py, holds())."""
    (bx, _), (ax, _) = centre(B), centre(A)
    w = A[2] - A[0]
    beyond = bx > ax + M_                      # (i)  centre beyond the anchor's centre
    close = B[0] - A[2] <= K_ * w              # (ii) gap at most k x anchor width
    overlap = not (B[3] < A[1] or B[1] > A[3])  # (iii) overlaps the anchor's vertical span (perp)
    return beyond, close, overlap


panels = [("Correct", (13.0, 8.0, 17.0, 13.0), "all three hold"),
          ("Wrong side", (1.0, 7.0, 4.5, 11.0), "fails (i)"),
          ("Too far", (19.5, 7.5, 23.5, 11.5), "fails (ii)"),
          ("No overlap", (12.0, 14.0, 15.5, 17.5), "fails (iii): perp only")]

fig, axes = plt.subplots(1, 4, figsize=(6.5, 2.45))
for i, (ax, (name, B, why)) in enumerate(zip(axes, panels)):
    ok = all(checks(B, A))
    col = P["blue_main"] if ok else P["red_strong"]
    ax_c, ay_c = centre(A)
    reach = A[2] + K_ * (A[2] - A[0])
    # perp band: the anchor's vertical span, extended sideways
    ax.add_patch(Rectangle((0, A[1]), 25, A[3] - A[1], fc=P["band"], ec="none", zorder=0))
    # anchor
    ax.add_patch(Rectangle((A[0], A[1]), A[2] - A[0], A[3] - A[1], fill=False, ec=P["anchor"], lw=1.8, zorder=2))
    ax.plot(ax_c, ay_c, "+", color=P["anchor"], ms=7, mew=1.6, zorder=3)
    ax.text(ax_c, A[1] - 0.7, "anchor A", ha="center", va="top", fontsize=7.5, color=P["anchor"],
            fontweight="bold")
    # thresholds of (i) and (ii)
    ax.vlines(ax_c + M_, 2.0, 20.0, color=P["grey_mid"], lw=0.9, ls=":", zorder=1)
    ax.vlines(reach, 2.0, 20.0, color=P["grey_mid"], lw=0.9, ls="--", zorder=1)
    # added box B and its centre
    ax.add_patch(Rectangle((B[0], B[1]), B[2] - B[0], B[3] - B[1], fc=col, alpha=0.25, ec=col, lw=1.8, zorder=2))
    bx, by = centre(B)
    ax.plot(bx, by, "o", color=col, ms=3.5, zorder=3)
    ax.text(bx, B[3] + 0.5, "B", ha="center", va="bottom", fontsize=8, color=col, fontweight="bold")
    # verdict line: which conditions hold
    flags = checks(B, A)
    txt = "   ".join(f"({r}) {'✓' if f else '✗'}" for r, f in zip(("i", "ii", "iii"), flags))
    ax.text(12.5, -1.2, txt, ha="center", va="top", fontsize=7.5, color=P["grey_dark"],
            family="DejaVu Sans")
    ax.text(0.0, 21.2, f"{'abcd'[i]}", fontsize=11, fontweight="bold", va="bottom")
    ax.text(2.3, 21.25, name, fontsize=9, fontweight="bold", va="bottom", color=col)
    ax.text(12.5, -3.2, why, ha="center", va="top", fontsize=7.5, color=col)
    ax.set_xlim(0, 25)
    ax.set_ylim(-4.6, 21)
    ax.set_aspect("equal")
    ax.set_axis_off()

# shared key for the threshold lines (drawn once, under panel a)
axes[0].text(ax_c + 0.4, 19.4, "centre of A", fontsize=6.5, color=P["grey_mid"], ha="left", va="center")
axes[0].text(reach + 0.4, 17.6, "A's right edge\n+ k·width", fontsize=6.5, color=P["grey_mid"], ha="left",
             va="center")
axes[3].text(24.8, A[3] + 0.5, "perp band", fontsize=6.5, color=P["anchor"], ha="right",
             va="bottom")

fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.02, wspace=0.08)
for ext in ("pdf", "png", "svg"):
    fig.savefig(os.path.join(HERE, f"fig_perp_rule.{ext}"), dpi=300)
for name, B, _ in panels:
    print(name, checks(B, A))
