#!/usr/bin/env python3
# muse-usage-histogram -- plot daily Muse usage as a histogram + timeline.
# Copyright (C) 2026 Fattah Muhammad Tahabi
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""
Plot daily Muse usage as a histogram + timeline.

Takes a CSV of daily token counts and draws two panels:
  1. Histogram: how many tokens on a typical active day (log scale).
  2. Timeline: tokens per day across the whole period (log scale).
     Gaps are days with zero usage.

Usage:
    python3 muse_usage_histogram.py
    python3 muse_usage_histogram.py --input my-usage.csv --output my-chart.png

Input CSV format (header required):
    date,tokens
    2026-09-01,0
    2026-09-02,53120
    ...

    One row per day. Days missing from the file count as zero.
    `tokens` is input + output tokens for that day.

Needs: matplotlib, numpy  (pip install -r requirements.txt)

Privacy: your data never leaves your machine. This script only reads
the CSV you point it at and writes a PNG next to it. The sample file in
data/ is synthetic example data -- replace it with your own CSV.
"""

import argparse
import csv
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def load_daily_usage(path):
    """Read date,tokens CSV -> dict of date -> tokens."""
    by_day = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            day = datetime.strptime(row["date"].strip(), "%Y-%m-%d").date()
            by_day[day] = int(row["tokens"])
    return by_day


def main():
    parser = argparse.ArgumentParser(
        description="Plot daily Muse usage: histogram + timeline.")
    parser.add_argument("--input", default="data/sample-daily-usage.csv",
                        help="CSV with date,tokens columns (default: %(default)s)")
    parser.add_argument("--output", default="muse-usage-histogram.png",
                        help="PNG file to write (default: %(default)s)")
    args = parser.parse_args()

    by_day = load_daily_usage(args.input)
    start, end = min(by_day), max(by_day)

    # Full calendar series, missing days = 0 tokens
    dates, tokens = [], []
    d = start
    while d <= end:
        dates.append(d)
        tokens.append(by_day.get(d, 0))
        d += timedelta(days=1)
    dates = np.array(dates)
    tokens = np.array(tokens, dtype=float)

    # ---- statistics ----
    active = tokens[tokens > 0]
    n_days = len(tokens)
    n_active = len(active)
    n_zero = n_days - n_active
    total = tokens.sum()
    median_active = float(np.median(active))
    mean_active = float(np.mean(active))
    max_i = int(np.argmax(tokens))
    max_date = dates[max_i]
    max_val = tokens[max_i]
    min_active_val = active.min()
    min_active_date = dates[tokens == min_active_val][0]

    print(f"days: {n_days}, active: {n_active}, zero: {n_zero}")
    print(f"first day: {start}, last day: {end}")
    print(f"total tokens: {total:,.0f}")
    print(f"median active day: {median_active:,.0f}")
    print(f"mean active day: {mean_active:,.0f}")
    print(f"max day: {max_date} {max_val:,.0f}")
    print(f"min nonzero day: {min_active_date} {min_active_val:,.0f}")

    # ---- plot ----
    plt.rcParams.update({"font.size": 11})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))

    # Panel A: histogram of daily usage (active days only), log x-axis
    lo = max(active.min(), 1)
    hi = max(active.max(), lo * 10)
    bins = np.logspace(np.log10(lo), np.log10(hi), 13)
    ax1.hist(active, bins=bins, color="#2f6fb2", edgecolor="white", linewidth=0.8)
    ax1.set_xscale("log")
    ax1.set_xlim(lo * 0.8, hi * 1.3)
    ax1.set_xticks([10 ** e for e in range(5, 9)
                    if lo <= 10 ** e <= hi])
    ax1.set_xticklabels([f"{10 ** e / 1e6:.0f}M" if 10 ** e >= 1e6 else f"{10 ** e / 1e3:.0f}K"
                         for e in range(5, 9) if lo <= 10 ** e <= hi])
    ax1.set_xlabel("Tokens used in a day (log scale)")
    ax1.set_ylabel("Number of days")
    ax1.set_title("How much did I use Muse on an active day?", fontweight="bold")
    ax1.axvline(median_active, color="#d95f02", linestyle="--", linewidth=1.5)
    ax1.text(median_active * 1.15, 7.4,
             f"median: {median_active/1e6:.1f}M", color="#d95f02", fontsize=10)
    ax1.grid(axis="y", alpha=0.3)
    ax1.spines[["top", "right"]].set_visible(False)

    # Panel B: daily usage over time, log y-axis (gaps = zero days)
    colors = ["#d95f02" if i == max_i else "#2f6fb2" for i in range(n_days)]
    ax2.bar(dates, tokens, width=0.9, color=colors)
    ax2.set_yscale("log")
    ax2.set_ylim(max(lo * 0.6, 1), hi * 2)
    ax2.set_yticks([10 ** e for e in range(5, 9)
                    if lo <= 10 ** e <= hi])
    ax2.set_yticklabels([f"{10 ** e / 1e6:.0f}M" if 10 ** e >= 1e6 else f"{10 ** e / 1e3:.0f}K"
                         for e in range(5, 9) if lo <= 10 ** e <= hi])
    ax2.set_xlabel(f"Date ({start.year})")
    ax2.set_ylabel("Tokens that day (log scale)")
    ax2.set_title("Daily usage over time — gaps are zero days", fontweight="bold")
    ax2.annotate(f"{max_date.strftime('%b %-d')}: {max_val/1e6:.0f}M tokens",
                 xy=(max_date, max_val),
                 xytext=(start + (end - start) * 0.35, hi),
                 arrowprops=dict(arrowstyle="->", color="#d95f02"),
                 color="#d95f02", fontsize=10)
    ax2.tick_params(axis="x", rotation=30)
    ax2.grid(axis="y", alpha=0.3)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.suptitle(f"My Muse usage: {start} – {end}", fontsize=15, fontweight="bold")
    fig.text(0.5, 0.045,
             f"{n_days} days  •  {n_active} active days  •  {n_zero} days with zero usage  •  "
             f"total {total/1e9:.2f} billion tokens",
             ha="center", fontsize=9.5, color="#555555")
    fig.text(0.5, 0.012,
             "Daily input + output tokens. Your data stays on your machine — "
             "this script only reads your CSV and writes a PNG.",
             ha="center", fontsize=9.5, color="#555555")
    fig.tight_layout(rect=[0, 0.08, 1, 0.96])

    fig.savefig(args.output, dpi=150)
    print("saved", args.output)


if __name__ == "__main__":
    main()
