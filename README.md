# Path of Exile 2 build library

[Open the website](https://onerok.github.io/poe2-kb/) · [Leaderboard spotlight](https://onerok.github.io/poe2-kb/leaderboard.html) · [Compare builds](https://onerok.github.io/poe2-kb/compare.html) · [League Crafting](https://onerok.github.io/poe2-kb/crafting.html) · [Suggested Atlas Setup](https://onerok.github.io/poe2-kb/atlas.html) · [Downloads](https://onerok.github.io/poe2-kb/downloads.html)

## 1.0

- [Acolyte of Chayula · Daggers](builds/1.0/chaula/README.md): local build guides and exact planner exports.
- [Leaderboard spotlight data](builds/1.0/leaderboard.json): ten external build references grouped by class, with ranks and timestamped chapters from the [Mobalytics video](https://www.youtube.com/watch?v=LYl-Sd8HDOY). These are a dated snapshot, not local exports.

Nine guides compare rotations, gem links, gear and passive trees. Each page links to the exact planner file used for the comparison.

| Start here | Guide |
| --- | --- |
| Level with Shades and carry them into maps | [[1.0] Perma Eclipse Dagger Acolyte of Chayula League Starter (Shades)](builds/1.0/chaula/guides/misoxshiru-eclipse-shades.md) |
| Try Decay with rare daggers | [Level 88 Acolyte of Chayula](builds/1.0/chaula/guides/korihor-ethereal-knives-decay.md) |
| Build around poison and Impale | [[1.0] Chayula Poison Daggers - Act One to Maps Build Guide [WIP]](builds/1.0/chaula/guides/kevlar-peterson-poison-daggers.md) |

- [Creator references](builds/1.0/references.json): source-linked builds outside the race snapshot, with external planners when available.

## League crafting

[Conquerors of Wraeclast crafting guide](crafting/1.0/league-crafting.md): currency by slot, bench steps, and worked ring and dagger examples. See the [Physical Two-Handed Swords guide](crafting/1.0/physical-swords.md) and the [item guide format](crafting/README.md) for adding other gear.

## Atlas

[Suggested Atlas setup for juiced maps](atlas/1.0/suggested-atlas.md): 1.0 mapping recommendations and their sources.

[Ritual farming guide](atlas/1.0/ritual.md): 1.0.1 Atlas choices, budget and premium tablet setups, official filtered Trade links, and Rite chain costs.

[City Expedition farming guide](atlas/1.0/city-expedition.md): 1.0.1 Hilda versus Doryani, exact Atlas choices, eight tablet searches, Delirium setup, Remnant priorities and profit accounting.

[Abyss farming guide](atlas/1.0/abyss.md): 1.0.1 Depths/coffer farming, Cleansed maps, city/Exile variant, exact Atlas selections, matched Trade filters and sourced budgets.

## Game data

[Data guide and refresh instructions](data/1.0/README.md) · [Pinned sources](data/1.0/sources.json) · [Gem catalog](data/1.0/gems.json)

Run `uv run poe2-kb restore` after cloning to populate the local source directories. Run `uv run poe2-kb check` to check for newer upstream commits.

Install the CLI once with `uv tool install --editable .` to use `poe2-kb verify` from anywhere in this checkout. From another directory, use `poe2-kb verify --repo /path/to/poe2-kb`.

## Source verification

For any YouTube source, read the complete original transcript before relying on video claims. Record reviewed coverage, keep key timestamps, and distinguish full-transcript evidence from visual-only, written-guide, player-report and extracted game-data evidence. If the transcript is unavailable, label the video unverified. See the [repository source standard](AGENTS.md#youtube-source-standard).

## Adding a build

Every build gets a catalog card and its own detail page with the same title, class, ascendancy, patch, player, status and source treatment. Start with a concise explanation and links to the original build and coverage. Don't list a planner or offer a comparison until the exact export is archived.

- For a build from the December leaderboard video, add a source-backed entry to `builds/1.0/leaderboard.json`. Use a unique stable slug; keep the rank and timestamp tied to this source. Identify variant or leveling guides instead of implying they're the ranked character's own guide.
- For a standalone creator guide without a local export, add a source-backed entry to `builds/1.0/references.json`.
- To pin an existing build on the home page, add its slug to `builds/1.0/favorites.json`. Favorites use the existing detail pages and do not change catalog counts.
- To add a dated Latest from Discord update on a creator reference, use its `discord_updates` list (`date`, `title`, `summary`, and optional public `sources`). Publish only paraphrased gameplay takeaways suitable for a public guide; never add private messages, user identifiers, or Discord links.
- For archival, follow the existing guide format and index/export conventions in the collection. Before promoting a discovery, check the player and snapshot against the original and preserve its existing public URL rather than creating a second entry.

## GitHub Pages

Use the title shown on the linked build page for the guide heading and index entry. For a character profile use the character name. For an unnamed export use the source page’s level and ascendancy label. Keep the slug stable when a title changes.

Edit the Markdown in `builds/1.0/chaula/guides/` and the accompanying build index. Edit `builds/1.0/leaderboard.json` for changes to the external spotlight. The [Pages workflow](.github/workflows/pages.yml) generates the public site on pushes to main. It publishes only the generated pages, site assets and build exports.

To preview locally, run `uv run scripts/site.py` and then `uv run -m http.server 8000 --bind 127.0.0.1 -d dist`. Open [the local preview](http://127.0.0.1:8000/).

Game art © Grinding Gear Games. The Monk illustration comes from the [Path of Building community tree assets](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/tree/bad4982d1ea62cfdaab8c7ddc50628cd16ce2f81/src/TreeData/1_0). Decorative icons come from [RePoE](https://github.com/repoe-fork/poe2/tree/56a32ad5592b0867e89889d3e572b340333e0482/data/Art/2DArt/SkillIcons/4K). This is an unofficial fan project.
