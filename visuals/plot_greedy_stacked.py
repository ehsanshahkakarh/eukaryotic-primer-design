#!/usr/bin/env python3
"""
Two stacked output PNGs:
  1. greedy_stacked_curves.png   — cumulative coverage curves for all 7 taxa
  2. greedy_stacked_marginal.png — per-primer marginal EC-contribution bars for all 7 taxa
Neocopepoda excluded. Order: Amoebozoa on top, then alphabetical.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = "/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data"
OUTPUT_DIR = os.path.join(BASE_DIR, "visuals")
Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

# Amoebozoa first, rest alphabetical
ORDER = ["Amoebozoa", "Alveolata", "Copepoda", "Discoba",
         "Rhizaria", "Sordariomycetes", "Stramenopiles"]

PANELS = {
    "Amoebozoa":       {"dir": "iterative_cluster_amoebozoa_v5",   "color": "#E63946"},
    "Alveolata":       {"dir": "iterative_cluster_alveolata",      "color": "#F77F00"},
    "Copepoda":        {"dir": "iterative_cluster_copepoda",       "color": "#FCBF49"},
    "Discoba":         {"dir": "iterative_cluster_discoba",        "color": "#06A77D"},
    "Rhizaria":        {"dir": "iterative_cluster_rhizaria",       "color": "#073B4C"},
    "Sordariomycetes": {"dir": "iterative_cluster_sordariomyceta", "color": "#8338EC"},
    "Stramenopiles":   {"dir": "iterative_cluster_stramenopiles",  "color": "#FF006E"},
}


def load_panel(panel_name):
    cfg = PANELS[panel_name]
    csv = os.path.join(BASE_DIR, cfg["dir"], "results", "greedy_top50_ec_v2.csv")
    if not os.path.exists(csv):
        print(f"  ✗ Missing: {csv}")
        return None
    df = pd.read_csv(csv)
    required = {"rank", "new_ec_added", "cumulative_ec", "cumulative_ec_pct"}
    if not required.issubset(df.columns):
        print(f"  ✗ {panel_name}: missing columns {required - set(df.columns)}")
        return None
    return df


def render_curves(loaded, output_path):
    """PNG 1: one cumulative-coverage curve per taxon, stacked vertically."""
    n = len(loaded)
    fig, axes = plt.subplots(n, 1, figsize=(13, 3.2 * n), constrained_layout=True)
    if n == 1:
        axes = [axes]

    for ax, (name, df) in zip(axes, loaded):
        color = PANELS[name]["color"]
        final_pct = df["cumulative_ec_pct"].max()
        n_primers = int(df["rank"].max())

        # Use cumulative_ec_pct instead of raw count
        ax.plot(df["rank"], df["cumulative_ec_pct"],
                linewidth=2.5, color=color,
                marker="o", markersize=4, markevery=max(1, len(df) // 20))
        ax.fill_between(df["rank"], 0, df["cumulative_ec_pct"], alpha=0.22, color=color)

        # Draw thresholds at 50%, 80%, 95% of 100% total umbrella
        # (Old logic used pct of max achieved, but user wants pct of umbrella)
        for pct in (50, 80, 95):
            if final_pct >= pct:
                idx = (df["cumulative_ec_pct"] - pct).abs().idxmin()
                ax.axhline(pct, color="firebrick", linestyle="--", alpha=0.45, linewidth=1.2)
                ax.text(df["rank"].max() * 0.985, pct,
                        f'{pct}% ({int(df.iloc[idx]["rank"])} primers)',
                        fontsize=8.5, va="bottom", ha="right",
                        bbox=dict(boxstyle="round,pad=0.2", facecolor="white",
                                  alpha=0.85, edgecolor="none"))

        # Black vertical line at rank 30 (selected panel boundary)
        ax.axvline(30, color="black", linewidth=1.5, linestyle="-", alpha=0.7)
        ax.text(30.6, ax.get_ylim()[1] * 0.97, "top-30",
                fontsize=8, va="top", ha="left", color="black", alpha=0.75)

        ax.set_title(f"{name}  ({final_pct:.1f}% umbrella coverage)",
                     fontsize=12, fontweight="bold", color=color, loc="left", pad=5)
        ax.set_ylabel("Cumulative coverage (%)", fontsize=10, fontweight="bold")
        ax.set_xlabel("Primer rank (greedy selection)", fontsize=10, fontweight="bold")
        ax.set_ylim(0, max(100, final_pct * 1.05))
        ax.grid(True, alpha=0.3)

    fig.suptitle("Greedy primer panel — cumulative EC coverage (percentage of umbrella)",
                 fontsize=15, fontweight="bold")
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓ wrote {output_path}")


def render_marginal(loaded, output_path):
    """PNG 2: one marginal-contribution bar plot per taxon, stacked vertically."""
    n = len(loaded)
    fig, axes = plt.subplots(n, 1, figsize=(13, 2.6 * n), constrained_layout=True)
    if n == 1:
        axes = [axes]

    for ax, (name, df) in zip(axes, loaded):
        color = PANELS[name]["color"]

        ax.bar(df["rank"], df["new_ec_added"], color=color, alpha=0.80, width=0.85)

        # Black vertical line at rank 30
        ax.axvline(30, color="black", linewidth=1.5, linestyle="-", alpha=0.7)
        ax.text(30.6, ax.get_ylim()[1] * 0.97, "top-30",
                fontsize=8, va="top", ha="left", color="black", alpha=0.75)

        ax.set_title(f"{name}  — unique EC sequences added per primer",
                     fontsize=12, fontweight="bold", color=color, loc="left", pad=5)
        ax.set_ylabel("New EC added", fontsize=10, fontweight="bold")
        ax.set_xlabel("Primer rank (greedy selection)", fontsize=10, fontweight="bold")
        ax.grid(axis="y", alpha=0.3)

    fig.suptitle("Greedy primer panel — marginal EC contribution per selected primer pair",
                 fontsize=15, fontweight="bold")
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓ wrote {output_path}")



def main():
    plt.style.use("seaborn-v0_8-darkgrid")
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]

    print("=" * 70)
    print("STACKED GREEDY FIGURES (excluding Neocopepoda)")
    print("=" * 70)

    loaded = []
    for name in ORDER:
        df = load_panel(name)
        if df is not None:
            loaded.append((name, df))
            print(f"  ✓ {name}: {len(df)} primers, {df['cumulative_ec_pct'].max():.1f}% coverage")

    print(f"\n[1/2] Curves")
    render_curves(loaded, os.path.join(OUTPUT_DIR, "greedy_stacked_curves.png"))

    print(f"\n[2/2] Marginal bars")
    render_marginal(loaded, os.path.join(OUTPUT_DIR, "greedy_stacked_marginal.png"))

    print("\nDone.")


if __name__ == "__main__":
    main()
