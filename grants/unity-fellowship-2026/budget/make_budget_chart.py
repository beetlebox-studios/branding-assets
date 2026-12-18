import csv
from collections import OrderedDict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
COLORS = ["#2a78d6", "#eb6834", "#1bb07a", "#d45385", "#0d3868", "#8a8a8a", "#7a5cc4", "#c9a227"]

totals = OrderedDict()
with open(HERE / "budget.csv", newline="", encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        totals[row["category"]] = totals.get(row["category"], 0) + int(row["amount"])

total = sum(totals.values())
labels = [f"{name}\n${amount:,} \u00b7 {amount / total:.0%}" for name, amount in totals.items()]

fig, ax = plt.subplots(figsize=(8, 5.2), dpi=200)
ax.pie(
    list(totals.values()),
    labels=labels,
    colors=COLORS[: len(totals)],
    startangle=70,
    labeldistance=1.15,
    counterclock=False,
    wedgeprops={"linewidth": 2, "edgecolor": "white"},
    textprops={"fontsize": 10},
)
ax.set_title(f"KATAMI budget by category: ${total:,}", fontsize=13, loc="left")
fig.tight_layout()
fig.savefig(HERE / "budget-breakdown.png")
print(f"total ${total:,}")
