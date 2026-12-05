"""Draw the before-and-after chart from results/run3-answer-first/summary.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
rows = [r for r in json.loads((ROOT / "results/run3-answer-first/summary.json").read_text())
        if r["retriever"] == "keyword"]
labels = {"original": "Original pages",
          "restructured": "Restructured pages",
          "restructured+metadata": "Restructured + metadata\nin the search index"}
series = [("page1", "Right page ranked 1st", "#257de0"),
          ("top1", "Right section ranked 1st", "#f47230")]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
fig, ax = plt.subplots(figsize=(10, 5.6), dpi=200)
bar_h, gap = 0.34, 0.03
for i, r in enumerate(rows):
    y = len(rows) - 1 - i
    for j, (key, name, color) in enumerate(series):
        yy = y + (bar_h + gap) / 2 - j * (bar_h + gap)
        ax.barh(yy, r[key], height=bar_h, color=color, label=name if i == 0 else None)
        ax.text(r[key] + 0.25, yy, f"{r[key]} of 20", va="center", color="#191919", fontsize=11)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([labels[r["run"]] for r in reversed(rows)], color="#191919")
ax.set_xlim(0, 22.5)
ax.set_xticks([0, 5, 10, 15, 20])
ax.tick_params(colors="#666666", length=0)
ax.xaxis.grid(True, color="#e6e6e6", linewidth=0.8)
ax.set_axisbelow(True)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xlabel("Questions answered (out of 20)", color="#666666")
title = fig.suptitle("Does restructuring docs help search find the answer?", ha="left",
                     fontsize=16, fontweight="bold", color="#191919")
ax.set_title("20 developer questions, Shaka Player DRM and streaming docs, keyword (BM25) retrieval",
             loc="left", fontsize=11, color="#666666", pad=26)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=11,
          borderaxespad=0.2, handlelength=1.2)
fig.tight_layout()
title.set_x(ax.get_position().x0)
fig.savefig(ROOT / "results/chart.png", facecolor="white")
