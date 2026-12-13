"""Shared formatting for case-study figures."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "joss-xiu-portfolio"

import matplotlib.pyplot as plt

INK = "#132740"
TEAL = "#067A78"
MUTED = "#496479"
PALE = "#D7E7ED"
CORAL = "#BB583E"


def figure(title: str, subtitle: str):
    fig, ax = plt.subplots(figsize=(8.5, 4.5), layout="constrained")
    fig.set_facecolor("#F8FBFD")
    fig.suptitle(title, x=0.035, ha="left", color=INK, fontsize=18, weight="bold")
    ax.set_title(subtitle, loc="left", color=MUTED, fontsize=10, pad=12)
    ax.set_facecolor("#F8FBFD")
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.tick_params(colors=INK, length=0, pad=6)
    ax.set_axisbelow(True)
    return fig, ax


def save_figure(fig, destination: Path) -> None:
    fig.savefig(destination, facecolor=fig.get_facecolor(), metadata={"Date": None})
    plt.close(fig)
