"""Plot styling and small figure helpers shared by the notebook and the tests.

The lecture is projected, so every figure uses a font size of at least 14 pt,
labelled axes with units, and a legend wherever more than one series appears.
"""

from __future__ import annotations

import pathlib

import matplotlib as mpl
import matplotlib.pyplot as plt

#: Two-colour scheme that survives most projectors and is colour-blind safe.
C_DATA = "#1f3f6e"
C_MODEL = "#d1495b"
C_ACCENT = "#2a9d8f"
C_MUTED = "#9aa5b1"


def use_lecture_style() -> None:
    """Set rcParams for projector-readable figures (idempotent)."""
    mpl.rcParams.update(
        {
            "figure.dpi": 110,
            "figure.figsize": (7.2, 4.6),
            "font.size": 14,
            "axes.titlesize": 16,
            "axes.labelsize": 15,
            "xtick.labelsize": 13,
            "ytick.labelsize": 13,
            "legend.fontsize": 13,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "savefig.bbox": "tight",
            "figure.autolayout": True,
        }
    )


def save(fig: plt.Figure, name: str, outdir: str | pathlib.Path = "figures") -> pathlib.Path:
    """Save a figure to `outdir` and return the path (directory created if needed)."""
    outdir = pathlib.Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / f"{name}.png"
    fig.savefig(path, dpi=150)
    return path
