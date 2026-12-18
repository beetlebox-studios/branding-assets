import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRANT = HERE.parent.parent / "grants" / "unity-fellowship-2026"
CUT_ORDER = [
    "Paid creators",
    "Short-form social freelancer",
    "Online showcases",
    "Launch trailer",
]
AREAS = [
    "Development",
    "Art",
    "Audio",
    "Marketing",
    "Tools and testing",
    "Fees",
    "Contingency",
]


def money(value):
    return f"${value:,.0f}"


def budget(facts):
    with open(GRANT / "budget" / "budget.csv", newline="") as handle:
        rows = [
            {
                "category": r["category"],
                "item": r["item"],
                "amount": int(r["amount"]),
                "rate": "",
            }
            for r in csv.DictReader(handle)
        ]
    goal = facts["goal"]
    kickstarter = round(goal * facts["kickstarter_fee_rate"])
    processing = round(goal * facts["kickstarter_processing_rate"])
    owed = kickstarter + processing
    for name in CUT_ORDER:
        row = next(r for r in rows if r["item"] == name)
        cut = min(owed, row["amount"])
        row["amount"] -= cut
        owed -= cut
    rows = [r for r in rows if r["amount"] > 0]
    index = (
        max(i for i, r in enumerate(rows) if r["category"] == "Tools and testing") + 1
    )
    rows[index:index] = [
        {
            "category": "Fees",
            "item": "Kickstarter fee",
            "amount": kickstarter,
            "rate": f"{facts['kickstarter_fee_rate']:.0%}",
        },
        {
            "category": "Fees",
            "item": "Payment processing",
            "amount": processing,
            "rate": f"{facts['kickstarter_processing_rate']:.0%}",
        },
    ]
    return rows


def write_budget(rows):
    with open(HERE / "budget.csv", "w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["category", "item", "amount", "rate"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def table(rows):
    totals = {a: sum(r["amount"] for r in rows if r["category"] == a) for a in AREAS}
    lines = ["| Area | Amount | Lines |", "| --- | --- | --- |"]
    for area in AREAS:
        items = ", ".join(
            f"{r['item']} {money(r['amount'])}" for r in rows if r["category"] == area
        )
        lines.append(f"| {area} | {money(totals[area])} | {items} |")
    return "\n".join(lines), sum(totals.values())


def main():
    facts = json.loads((GRANT / "facts.json").read_text())
    rows = budget(facts)
    write_budget(rows)
    text, total = table(rows)
    template = (HERE / "story.template.md").read_text()
    values = {key: str(value) for key, value in facts.items()}
    values["goal"] = money(facts["goal"])
    values["budget_table"] = text
    values["budget_total"] = money(total)
    for key, value in values.items():
        template = template.replace("{" + key + "}", value)
    (HERE / "story-draft.md").write_text(template)


if __name__ == "__main__":
    main()
