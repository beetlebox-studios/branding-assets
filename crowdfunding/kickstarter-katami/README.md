# KATAMI Kickstarter: asset kit (shelved)

Shelved until after the Unity Fellowship decision. Nothing here is hand-maintained against the grant: run `python3 sync.py` after any change to `grants/unity-fellowship-2026/facts.json` or `budget/budget.csv`, and `budget.csv` and `story-draft.md` regenerate. Edit `story.template.md`, not `story-draft.md`.

Goal: $50,000, the same amount as the Unity Fellowship application. Kickstarter takes its fees out of the pledges, so the fees are a listed line in `budget.csv` and come out of the marketing budget. Everything else matches `grants/unity-fellowship-2026/budget/`.

This folder gathers what the page needs. Nothing here is published until the team decides.

- `story-draft.md`: generated from `story.template.md`.
- `sync.py`: regenerates `budget.csv` and `story-draft.md`. Fees come out of marketing.
- `asset-checklist.md`: every image, clip and link the page needs, with status and source.
- `budget.csv`: the budget with the fee lines. `rate` is the percentage of the goal.

## How Kickstarter works, for planning

- All or nothing. Pledges are collected only if the goal is met by the deadline. If it is missed, nobody is charged and the team pays no fees.
- Campaigns run 1 to 60 days. The goal and deadline are locked once the project launches.
- Fees are about 5% to Kickstarter plus about 3% to 5% payment processing, on funded projects only. The rates are in `facts.json`, set to 5% and 4%. Check the current rates on Kickstarter before launch.
- Kickstarter expects a real, working project to show. Use captures of the actual game, not mockups or renderings. Projects must make something to share with backers, be honest and clearly presented, and cannot offer financial returns.

## Decisions before launch

- Who runs the campaign and where the money lands: a personal account or a business entity. This also decides taxes.
- What happens if both the Unity Fellowship and this campaign fund the same budget. Say so on the page.
- Whether the Fellowship terms say anything about other funding. Read the official terms.
- Campaign length, launch date and reward tiers.
- Because the goal is all or nothing, whether $50,000 is a goal the audience can reach, and what the team does if it is missed.
