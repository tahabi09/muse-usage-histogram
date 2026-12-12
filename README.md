# Muse Usage Histogram

Plot your daily Muse usage (input + output tokens) as a histogram and a
timeline. Built to show my MSIS 2233 students what a real, messy
distribution looks like — zero-inflated, right-skewed, and with a few
very heavy days.

The interesting part isn't the histogram — anyone can make one. The whole
project — the script, the docs, and the post announcing it — was built
with MUSE AI.

> The chart itself is in this repo as `muse-usage-histogram.png` — run the
> script to regenerate it after updating the data.

![My daily Muse usage, Sep 1 – Dec 11, 2026](muse-usage-histogram.png)

## What the data shows

The chart above is drawn from my real daily usage in
`data/sample-daily-usage.csv` (102 days, Sep 1 – Dec 11, 2026):

| | |
|---|---|
| Days covered | 102 |
| Active days | 49 |
| Zero-usage days | 53 |
| Total tokens | ~1.77 billion |
| Median active day | ~2.6M tokens |
| Mean active day | ~36.2M tokens |
| Busiest day | Dec 10 — ~377M tokens |

Dec 11 is a partial day (counted through about 10:43 PM CT) and still
growing, so the total keeps rising — this is my usage so far, not a
final number.

The mean is more than 14× the median: a few very heavy days pull the average
far above the typical day. That is the whole lesson — for skewed data, the
median describes "typical" better than the mean.

## How to run

```bash
pip install -r requirements.txt
python3 muse_usage_histogram.py
```

This draws the chart from `data/sample-daily-usage.csv` and saves it as
`muse-usage-histogram.png`, printing the summary stats to the terminal.

## Use your own data

Make a CSV with one row per day:

```csv
date,tokens
2026-09-01,0
2026-09-02,53120
```

Then run:

```bash
python3 muse_usage_histogram.py --input my-usage.csv --output my-chart.png
```

Days missing from the file count as zero. `tokens` is input + output
tokens for that day.

## Files

- `muse_usage_histogram.py` — the script (reads a CSV, draws the chart)
- `data/sample-daily-usage.csv` — my real daily usage, Sep 1 – Dec 11, 2026
- `muse-usage-histogram.png` — the chart drawn from that data
- `requirements.txt` — matplotlib, numpy

## Privacy

The data in `data/sample-daily-usage.csv` is my real daily Muse usage
(Sep 1 – Dec 11, 2026; Dec 11 is a partial day, counted through about
10:43 PM CT). It contains only one number per day — the total
input + output tokens — and no message content, no prompts, nothing about
what was asked. Your own CSV never leaves your machine: the script only
reads the file you point it at and writes a PNG next to it.

## License

GNU General Public License v3.0 — see [LICENSE](LICENSE). You are free to
use, copy, modify, and share this project, but any modified version you
share must also be released under the GPL-3.0, with the same freedoms —
so the work stays open, and nobody can take it private and call it their own.

## Acknowledgments

Alhamdulillah — all praise belongs to Allah, by whose grace this project exists.

Built with MUSE AI — from the code and documentation in this repository to the LinkedIn post announcing it.
