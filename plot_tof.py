"""
plot_tof.py  —  DAMSA Time-of-Flight Histogram
Plots all particle types found in the CSV (photon, neutron, electron, positron).
Usage:
    python plot_tof.py tof_data.csv --bin-width 0.5
    python plot_tof.py tof_data.csv --bin-width 1.0
"""

import argparse
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

# Consistent colours and display names for known particle types.
# Any unexpected type in the CSV gets an auto-assigned colour.
PARTICLE_STYLE = {
    "photon"   : {"color": "steelblue", "label": "Photons"},
    "neutron"  : {"color": "tomato",    "label": "Neutrons"},
    "electron" : {"color": "mediumseagreen", "label": "Electrons"},
    "positron" : {"color": "darkorange",     "label": "Positrons"},
}

def main():
    parser = argparse.ArgumentParser(description="Plot TOF histogram from DAMSA simulation CSV")
    parser.add_argument("csv", help="Path to tof_data.csv")
    parser.add_argument("--bin-width", type=float, required=True,
                        help="Width of each time bin in ns (e.g. 0.5)")
    args = parser.parse_args()

    # ── Load data ─────────────────────────────────────────────────────────────
    try:
        df = pd.read_csv(args.csv)
    except FileNotFoundError:
        sys.exit(f"Error: could not find '{args.csv}'")

    # Discover every particle type present in this particular CSV
    species = [p for p in df["particle"].unique() if len(df[df["particle"] == p]) > 0]
    if not species:
        sys.exit("Error: CSV contains no particle rows.")

    data = {p: df[df["particle"] == p]["global_time_ns"].values for p in species}

    # ── Build shared bins across all species ──────────────────────────────────
    all_times = np.concatenate(list(data.values()))
    t_min = 0.0
    t_max = np.ceil(all_times.max() / args.bin_width) * args.bin_width
    bins  = np.arange(t_min, t_max + args.bin_width, args.bin_width)
    bin_centers = (bins[:-1] + bins[1:]) / 2

    n  = len(species)
    bar_width = args.bin_width / n * 0.9          # divide bin width among species
    offsets   = np.linspace(-(n - 1) / 2, (n - 1) / 2, n) * bar_width

    # Auto-assign colours for any unknown particle type
    fallback_colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    fallback_idx = 0

    # ── Plot ──────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(13, 6))

    for i, ptype in enumerate(species):
        times  = data[ptype]
        counts, _ = np.histogram(times, bins=bins)
        style  = PARTICLE_STYLE.get(ptype)
        if style:
            color = style["color"]
            label = f"{style['label']} (n={len(times)})"
        else:
            color = fallback_colors[fallback_idx % len(fallback_colors)]
            fallback_idx += 1
            label = f"{ptype.capitalize()} (n={len(times)})"

        ax.bar(bin_centers + offsets[i], counts, width=bar_width,
               color=color, label=label, alpha=0.85)

    ax.set_xlabel("Global arrival time (ns)", fontsize=13)
    ax.set_ylabel("Counts", fontsize=13)
    ax.set_title(
        f"DAMSA Time-of-Flight at detector entrance  |  bin width = {args.bin_width} ns",
        fontsize=14)
    ax.legend(fontsize=12)
    ax.set_xlim(t_min, t_max)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    os.makedirs("build", exist_ok=True)
    out = os.path.join("build", "tof_histogram.png")
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    print(f"Saved {out}")
    plt.show()

if __name__ == "__main__":
    main()
