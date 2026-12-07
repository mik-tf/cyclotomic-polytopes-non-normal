"""Generate the three vector figures for the cyclotomic polytopes introductory text.

Outputs PDF vector graphics under intro/figures/ (embedded in intro/intro.md)
and optional PNG previews for visual inspection.
"""
import math
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Rectangle

OUT_DIR = Path(__file__).resolve().parent
PREVIEW_DIR = Path(os.environ.get("FIG_PREVIEW_DIR", "")) if os.environ.get("FIG_PREVIEW_DIR") else None

# Muted archival typography and palette matching Latin Modern / AoE style
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif", "Computer Modern Roman", "CMU Serif"],
    "mathtext.fontset": "cm",
    "axes.edgecolor": "#4A5568",
    "axes.linewidth": 0.8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

NAVY = "#1B365D"
SLATE = "#4A5568"
LIGHT_BG = "#F6F8FB"
GRID_GRAY = "#CBD5E0"
AMBER = "#C07A28"
AMBER_LIGHT = "#FDF3E7"
CRIMSON = "#A63446"
CRIMSON_LIGHT = "#FBECEF"
TEAL = "#2B6E63"
TEAL_LIGHT = "#EBF5F3"
NAVY_LIGHT = "#EAF0F7"


def save(fig, stem):
    pdf_path = OUT_DIR / f"{stem}.pdf"
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.08)
    if PREVIEW_DIR is not None:
        PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(PREVIEW_DIR / f"{stem}.png", dpi=180, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"Wrote {pdf_path}")


def make_fig1():
    """Figure 1: Normality of C_3 on Z[zeta_3] vs the Lemma E non-normal trap."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.15), gridspec_kw={"width_ratios": [1.05, 1.15]})
    fig.subplots_adjust(wspace=0.22)

    # --- Left panel: C_3 and 2 C_3 in Z[zeta_3] ---
    ax1.set_aspect("equal")
    w = complex(math.cos(2 * math.pi / 3), math.sin(2 * math.pi / 3))
    pts_grid = []
    for a in range(-3, 4):
        for b in range(-3, 4):
            z = a + b * w
            if abs(z.real) <= 2.35 and abs(z.imag) <= 2.15:
                pts_grid.append((z.real, z.imag))
    gx, gy = zip(*pts_grid)
    ax1.scatter(gx, gy, s=18, color="#B8C4D4", zorder=1)

    roots3 = [complex(1, 0), w, w * w]
    tri1 = [(z.real, z.imag) for z in roots3]
    tri2 = [(2 * z.real, 2 * z.imag) for z in roots3]

    ax1.add_patch(Polygon(tri2, closed=True, facecolor=NAVY_LIGHT, edgecolor=NAVY, lw=1.6, ls="--", zorder=2))
    ax1.add_patch(Polygon(tri1, closed=True, facecolor="#D6E4F2", edgecolor=NAVY, lw=2.0, zorder=3))

    # Lattice points of C_3 (vertices + origin)
    c3_pts = tri1 + [(0.0, 0.0)]
    ax1.scatter([p[0] for p in c3_pts], [p[1] for p in c3_pts], s=58, color=NAVY, zorder=5)

    # All lattice points in 2 C_3 outside C_3: sums of 2 roots (vertices and edge midpoints)
    two_c3_extra = []
    for i in range(3):
        for j in range(i, 3):
            z = roots3[i] + roots3[j]
            if abs(z) > 0.5:
                two_c3_extra.append((z.real, z.imag))
    ax1.scatter([p[0] for p in two_c3_extra], [p[1] for p in two_c3_extra],
                s=58, facecolor=TEAL, edgecolor="white", linewidth=0.9, zorder=5)

    # Annotate one clean decomposition: 1 + zeta_3
    mid = roots3[0] + roots3[1]
    ax1.annotate("", xy=(mid.real, mid.imag), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.4, shrinkA=5, shrinkB=5), zorder=4)
    ax1.annotate(r"$1 + \zeta_3$", xy=(mid.real, mid.imag), xytext=(mid.real + 0.24, mid.imag + 0.24),
                 fontsize=9.3, color=TEAL, fontweight="bold")
    ax1.text(1.16, -0.05, r"$1$", fontsize=10, color=NAVY, va="center")
    ax1.text(-0.56, 1.07, r"$\zeta_3$", fontsize=10, color=NAVY, ha="center")
    ax1.text(-0.56, -1.12, r"$\zeta_3^2$", fontsize=10, color=NAVY, ha="center")
    ax1.text(0.14, -0.22, r"$0$", fontsize=9.5, color=NAVY)
    ax1.text(1.42, -1.55, r"$2\,C_3$", fontsize=10.5, color=NAVY, fontweight="bold")
    ax1.text(-0.34, 0.22, r"$C_3$", fontsize=10.5, color=NAVY, fontweight="bold")

    ax1.set_xlim(-1.45, 2.35)
    ax1.set_ylim(-2.05, 2.05)
    ax1.set_xticks([])
    ax1.set_yticks([])
    for sp in ax1.spines.values():
        sp.set_color("#CBD5E0")
    ax1.set_title(r"(a) Normal: every grid point in $2\,C_3$ is a sum of 2", fontsize=10.0, color=NAVY, pad=8)

    # --- Right panel: The Lemma E trap on a boundary face F ---
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 8.2)
    ax2.axis("off")
    ax2.set_title(r"(b) Non-normal trap on a boundary face $F$ (Lemma E)", fontsize=10.0, color=NAVY, pad=8)

    # Outer card
    ax2.add_patch(FancyBboxPatch((0.25, 0.25), 9.5, 7.65, boxstyle="round,pad=0.16",
                                 facecolor=LIGHT_BG, edgecolor=GRID_GRAY, lw=1.0))

    # Top explanation box: fractional recipe c
    ax2.add_patch(FancyBboxPatch((0.65, 5.75), 8.7, 1.75, boxstyle="round,pad=0.12",
                                 facecolor="white", edgecolor=NAVY, lw=1.2))
    ax2.text(5.0, 7.05, r"Unique relation line:  $n(t) = c + t\,a$", ha="center", va="center",
             fontsize=10.2, color=NAVY, fontweight="bold")
    ax2.text(5.0, 6.22, r"Start at $c_w = \frac{1}{2}$ on odd $a_w$ and $c_w = 0$ where $a_w = \pm 2$",
             ha="center", va="center", fontsize=8.4, color=SLATE)

    # Blocked bars left & right of t = 0 (cleanly without line striking through text)
    y_bar = 3.95
    ax2.add_patch(FancyBboxPatch((0.75, y_bar - 0.36), 3.70, 0.72, boxstyle="round,pad=0.06",
                                 facecolor=CRIMSON_LIGHT, edgecolor=CRIMSON, lw=1.0, zorder=2))
    ax2.add_patch(FancyBboxPatch((5.55, y_bar - 0.36), 3.70, 0.72, boxstyle="round,pad=0.06",
                                 facecolor=AMBER_LIGHT, edgecolor=AMBER, lw=1.0, zorder=2))
    ax2.plot([4.50, 5.50], [y_bar, y_bar], color=NAVY, lw=1.8, zorder=2)
    ax2.scatter([5.0], [y_bar], s=78, color=NAVY, zorder=5)
    ax2.text(5.0, y_bar + 0.56, r"$t = 0$", ha="center", va="bottom", fontsize=10.2, color=NAVY, fontweight="bold")
    ax2.text(2.60, y_bar, r"$t < 0$ blocked", ha="center", va="center", fontsize=9.0, color=CRIMSON, fontweight="bold", zorder=3)
    ax2.text(7.40, y_bar, r"$t > 0$ blocked", ha="center", va="center", fontsize=9.0, color=AMBER, fontweight="bold", zorder=3)

    # Why each side is blocked (well separated)
    ax2.text(2.60, 2.75, r"$a_{w_+} = +2$ gives" + "\n" + r"$n_{w_+} = 2t < 0$",
             ha="center", va="center", fontsize=8.5, color=CRIMSON)
    ax2.text(7.40, 2.75, r"$a_{w_-} = -2$ gives" + "\n" + r"$n_{w_-} = -2t < 0$",
             ha="center", va="center", fontsize=8.5, color=AMBER)

    # Bottom conclusion pill (2 clean lines well inside borders)
    ax2.add_patch(FancyBboxPatch((0.65, 0.62), 8.7, 1.32, boxstyle="round,pad=0.12",
                                 facecolor=NAVY_LIGHT, edgecolor=NAVY, lw=1.1))
    ax2.text(5.0, 1.48,
             r"Only $t = 0$ keeps all weights nonnegative,",
             ha="center", va="center", fontsize=8.8, color=NAVY, fontweight="bold")
    ax2.text(5.0, 0.98,
             r"but $n(0) = c$ has $\frac{1}{2}$ entries (no integer sum exists).",
             ha="center", va="center", fontsize=8.6, color=NAVY)

    save(fig, "fig1_normality")


def make_fig2():
    """Figure 2: The 3 x 5 x 7 box model of base face B of C_105."""
    # Exact relation a on the 3 x 5 x 7 base face B from Appendix A
    A_B = [
        [
            [None, None, -1, None, None, None, -1],
            [None, -1, None, None, None, 1, None],
            [None, None, None, None, None, None, -1],
            [None, None, None, 1, None, None, None],
            [1, None, None, 1, None, None, None],
        ],
        [
            [None, 1, None, None, None, 1, None],
            [None, None, 1, None, None, 2, 1],
            [None, 1, 1, None, None, 1, None],
            [-1, None, None, None, -1, None, None],
            [None, None, None, None, -1, None, None],
        ],
        [
            [None, None, None, None, 1, None, None],
            [-1, -2, None, -1, None, None, None],
            [None, None, 1, None, 1, None, None],
            [-1, -1, None, None, None, -1, None],
            [None, -1, None, None, None, -1, None],
        ],
    ]

    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.65))
    fig.subplots_adjust(wspace=0.22, bottom=0.20, top=0.84)

    color_map = {
        None: ("#F4F6F9", "#A0AEC0", ""),
        1: (TEAL_LIGHT, TEAL, "+1"),
        -1: (NAVY_LIGHT, NAVY, "-1"),
        2: (AMBER_LIGHT, AMBER, "+2"),
        -2: (CRIMSON_LIGHT, CRIMSON, "-2"),
    }

    for idx, ax in enumerate(axes):
        ax.set_xlim(-0.5, 6.5)
        ax.set_ylim(-0.5, 4.5)
        ax.set_aspect("equal")
        ax.invert_yaxis()
        for j in range(5):
            for l in range(7):
                val = A_B[idx][j][l]
                fc, tc, lbl = color_map[val]
                is_even = val in (2, -2)
                rect = Rectangle(
                    (l - 0.46, j - 0.46), 0.92, 0.92,
                    facecolor=fc,
                    edgecolor=tc if is_even else ("#94A3B8" if val is not None else "#DCE3EC"),
                    linewidth=1.9 if is_even else (0.9 if val is not None else 0.5),
                    zorder=2 if val is not None else 1,
                )
                ax.add_patch(rect)
                if lbl:
                    ax.text(l, j, lbl, ha="center", va="center",
                            fontsize=9.2 if is_even else 8.4,
                            fontweight="bold" if is_even else "normal",
                            color=tc, zorder=3)
                else:
                    ax.plot(l, j, marker=".", markersize=2.6, color="#CBD5E0", zorder=2)

        ax.set_xticks(range(7))
        ax.set_yticks(range(5))
        ax.tick_params(axis="both", labelsize=8.0, length=0, colors=SLATE)
        ax.set_xlabel(r"axis 3: $l \in \{0,\dots,6\}$", fontsize=8.5, color=SLATE, labelpad=4)
        if idx == 0:
            ax.set_ylabel(r"axis 2: $j \in \{0,\dots,4\}$", fontsize=8.5, color=SLATE, labelpad=4)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(rf"Slice $i = {idx}$", fontsize=10.2, color=NAVY, fontweight="bold", pad=6)

    fig.suptitle(r"Base face $B$ inside the $3 \times 5 \times 7$ box of $C_{105}$ (30 tight vertices, 28 odd $\pm 1$, one $+2$, one $-2$)",
                 fontsize=10.3, color=NAVY, y=0.97)

    # Legend bar at bottom
    legend_ax = fig.add_axes([0.08, 0.02, 0.84, 0.10])
    legend_ax.axis("off")
    legend_ax.set_xlim(0, 10)
    legend_ax.set_ylim(0, 1)
    items = [
        (0.25, TEAL_LIGHT, TEAL, "+1", r"$a = +1$ (14 cells, weight $\frac{1}{2}$)"),
        (2.80, NAVY_LIGHT, NAVY, "-1", r"$a = -1$ (14 cells, weight $\frac{1}{2}$)"),
        (5.35, AMBER_LIGHT, AMBER, "+2", r"$a = +2$ traps $t \geq 0$"),
        (7.70, CRIMSON_LIGHT, CRIMSON, "-2", r"$a = -2$ traps $t \leq 0$"),
    ]
    for x, fc, tc, sym, text in items:
        legend_ax.add_patch(Rectangle((x, 0.22), 0.34, 0.56, facecolor=fc, edgecolor=tc, lw=1.3))
        legend_ax.text(x + 0.17, 0.50, sym, ha="center", va="center", fontsize=8.0, fontweight="bold", color=tc)
        legend_ax.text(x + 0.44, 0.50, text, ha="left", va="center", fontsize=8.2, color=SLATE)

    save(fig, "fig2_box105")


def make_fig3():
    """Figure 3: How the proof grows from base faces 105 and 385 via Lemma XX and Lemma T."""
    fig, ax = plt.subplots(figsize=(9.5, 4.35))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc, ec, title_color=NAVY):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12",
                                    facecolor=fc, edgecolor=ec, lw=1.4, zorder=2))
        ax.text(x + w / 2, y + h * 0.69, title, ha="center", va="center",
                fontsize=9.4, fontweight="bold", color=title_color, zorder=3)
        ax.text(x + w / 2, y + h * 0.29, body, ha="center", va="center",
                fontsize=8.2, color=SLATE, zorder=3)

    def arrow(x1, y1, x2, y2, label="", dy=0.18, color=NAVY):
        arr = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>,head_length=6,head_width=3.5",
                              color=color, lw=1.5, zorder=3)
        ax.add_patch(arr)
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, label, ha="center", va="center",
                    fontsize=8.2, fontweight="bold", color=color,
                    bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.9))

    # Top track: Base face B (105) -> Lemma XX -> Lemma T (3 | m)
    box(0.20, 3.25, 2.40, 1.42,
        r"Base face $B$ ($m = 105$)",
        r"$3 \times 5 \times 7$ box, $|S| = 30$" + "\nexact cert + extenders $W, V, z$",
        NAVY_LIGHT, NAVY)

    box(4.00, 3.25, 2.60, 1.42,
        r"All triples $3 \times q \times r$",
        r"odd primes $5 \leq q < r$" + "\n" + r"(e.g. $165, 195, 231, 429, \dots$)",
        TEAL_LIGHT, TEAL, title_color=TEAL)

    box(8.00, 3.25, 2.40, 1.42,
        r"All odd $m$ with $3 \mid m$",
        r"$\geq 3$ distinct prime factors" + "\n(proved: $C_m$ not normal)",
        NAVY_LIGHT, NAVY)

    arrow(2.74, 3.96, 3.86, 3.96, label="Lemma XX", dy=0.34, color=TEAL)
    arrow(6.74, 3.96, 7.86, 3.96, label="Lemma T", dy=0.34, color=NAVY)

    # Middle track: Base face 385 -> Lemma T (385 | m)
    box(0.20, 1.45, 2.40, 1.35,
        r"Base face at $m = 385$",
        r"$5 \times 7 \times 11$ box, $|S| = 52$" + "\nexact cert, $h = 24$, rank $51$",
        AMBER_LIGHT, AMBER, title_color=AMBER)

    box(8.00, 1.45, 2.40, 1.35,
        r"All odd $m$ with $385 \mid m$",
        r"smallest prime $5$ ($\gcd(m, 3) = 1$)" + "\n(proved: $C_m$ not normal)",
        AMBER_LIGHT, AMBER, title_color=AMBER)

    arrow(2.74, 2.12, 7.86, 2.12, label="Lemma T (tensor with extra primes > 5)", dy=0.28, color=AMBER)

    # Bottom bar: Open conjecture frontier
    ax.add_patch(FancyBboxPatch((0.20, 0.20), 10.20, 0.88, boxstyle="round,pad=0.10",
                                facecolor=CRIMSON_LIGHT, edgecolor=CRIMSON, lw=1.1, ls="--", zorder=2))
    ax.text(5.30, 0.78,
            r"Open conjecture frontier: odd $m$ with smallest prime $p \geq 5$ and $385$ not dividing $m$",
            ha="center", va="center", fontsize=8.8, fontweight="bold", color=CRIMSON)
    ax.text(5.30, 0.42,
            r"Smallest open triples: $455 = 5 \cdot 7 \cdot 13$,  $595 = 5 \cdot 7 \cdot 17$,  $665 = 5 \cdot 7 \cdot 19$,  $715 = 5 \cdot 11 \cdot 13$  (even $m$ also open)",
            ha="center", va="center", fontsize=8.0, color=SLATE)

    ax.text(5.30, 5.02, "Architecture of the Main Theorem: from two verified base faces to two infinite families",
            ha="center", va="center", fontsize=10.3, fontweight="bold", color=NAVY)

    save(fig, "fig3_proof_growth")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
