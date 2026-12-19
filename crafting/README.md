# Crafting guide format

Keep league systems and bench instructions in the Crafting hub. For each item type, add a Markdown guide under the matching patch directory and register its filename stem, title and short summary in `scripts/site.py` under `crafting_guides`. The generator gives each guide its own URL and adds it to the Crafting hub. Leave old URLs stable.

Use the same pattern for each guide:

1. Patch, league and exact item scope, including what the recipe does not cover.
2. A budget chooser: starting item, main spend, expected outcome and a stop point on each tier. Date any price examples rather than promising current prices.
3. Base and mod checklist: rarity, item level when proven, affix side, open slots and any existing craft, fracture or corruption constraints.
4. Ordered recipes: exact materials, what each action adds or can destroy, the expected before/after affixes, and what to do when a roll misses.
5. Define a finished result. For ordinary six-affix rares, show how to fill all three prefixes and three suffixes with additive currency after targeted steps. An open slot is an unfinished base unless the item's own rules prevent filling it. If intentionally reserving a slot, name the next craft. A reroll budget cap ends gambling, not the additive finish.
6. Separate optional finishes from core steps. Link creator timestamps for demonstrations and current tooltips for game rules.

Verify with `uv run scripts/site.py`. Keep the written instructions in source Markdown, not the generated site.
