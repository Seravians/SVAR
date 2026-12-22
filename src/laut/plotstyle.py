"""Gaya gambar statis untuk paper (dipakai laut.karhutla dan laut.svar): permukaan terang, grid resesif, label EN."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Slot 1–3 palet referensi dataviz, lolos validasi all-pairs (mode terang). Slot 3 < 3:1, jadi garis diberi label langsung.
COLORS = ["#2a78d6", "#eb6834", "#1baf7a"]
SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"


def style(ax) -> None:
    ax.set_facecolor(SURFACE)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def save(fig, path, note: str, rect: tuple[float, float, float, float] = (0, 0.03, 1, 1)) -> None:
    fig.text(0.01, 0.01, note, fontsize=7, color=MUTED)
    fig.tight_layout(rect=rect)
    fig.savefig(path, dpi=200, facecolor=SURFACE)
    plt.close(fig)
