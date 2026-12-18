# KATAMI: Unity Fellowship 2026 application

Submissions close 5:00 PM ET on December 18, 2026, through the portal linked from unity.com/fellowship. One application per project.

This repository is public. Keep drafts factual and free of personal contact details and internal discussion. The build password in 05 and 09 is a temporary one and must be changed after review.

## How the files work

Each form question has its own file in `responses/`. Every file has two parts:

- **Prompt**, between `<!-- prompt:start -->` and `<!-- prompt:end -->`. Verbatim from the form. Do not edit it. `prompts.lock.json` stores a hash of each prompt and `apply.py check` fails if one changes.
- **Response**, between `<!-- response:start -->` and `<!-- response:end -->`. The working draft. Edit freely.

The front matter holds the owner, the word limit and whether the question is required.

```
python3 apply.py check
python3 apply.py build
```

`check` reports each response's word count against its limit, unresolved `[bracketed]` placeholders, and any changed prompt. `build` writes `SUBMISSION.md`, the responses in form order, ready to paste into the portal.

## Folders

- `responses/`: the eleven questions.
- `deck/`: deck outline, video shot list and roadmap.
- `budget/`: `budget.csv` is the data; `python3 budget/make_budget_chart.py` redraws `budget-breakdown.png` from it. The live spreadsheet has the same numbers.

## Angle

A small, curated, design-first puzzle game, finished by a team with unusually deep Unity tooling and custom URP rendering. The pitch leads with the player experience; tools and rendering are the evidence that the game will ship and why it looks the way it does.

## Open items

Placeholders in `[brackets]` need facts only the team has: release month, roadmap dates, reviewer level-jump note, known issues, named tools, contingency use. Shared facts (counts, price, hours, platforms, links) live in `facts.json`.
