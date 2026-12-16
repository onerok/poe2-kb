# Path of Exile 2 build library

[Open the website](https://onerok.github.io/poe2-kb/) · [Compare builds](https://onerok.github.io/poe2-kb/compare.html) · [Downloads](https://onerok.github.io/poe2-kb/downloads.html)

## 1.0

[Acolyte of Chayula · Daggers](builds/1.0/chaula/README.md)

Nine guides compare rotations, gem links, gear and passive trees. Each page links to the exact planner file used for the comparison.

| Start here | Guide |
| --- | --- |
| Level with Shades and carry them into maps | [[1.0] Perma Eclipse Dagger Acolyte of Chayula League Starter (Shades)](builds/1.0/chaula/guides/misoxshiru-eclipse-shades.md) |
| Try Decay with rare daggers | [Level 88 Acolyte of Chayula](builds/1.0/chaula/guides/korihor-ethereal-knives-decay.md) |
| Build around poison and Impale | [[1.0] Chayula Poison Daggers - Act One to Maps Build Guide [WIP]](builds/1.0/chaula/guides/kevlar-peterson-poison-daggers.md) |

## Game data

[Data guide and refresh instructions](data/1.0/README.md) · [Pinned sources](data/1.0/sources.json) · [Gem catalog](data/1.0/gems.json)

Run `uv run poe2-kb restore` after cloning to populate the local source directories. Run `uv run poe2-kb check` to check for newer upstream commits.

Install the CLI once with `uv tool install --editable .` to use `poe2-kb verify` from anywhere in this checkout. From another directory, use `poe2-kb verify --repo /path/to/poe2-kb`.

## GitHub Pages

Use the title shown on the linked build page for the guide heading and index entry. For a character profile use the character name. For an unnamed export use the source page’s level and ascendancy label. Keep the slug stable when a title changes.

Edit the Markdown in `builds/1.0/chaula/guides/` and the accompanying build index. The [Pages workflow](.github/workflows/pages.yml) generates the public site on pushes to main. It publishes only the generated pages, site assets and build exports.

To preview locally, run `uv run scripts/site.py` and then `uv run -m http.server 8000 --bind 127.0.0.1 -d dist`. Open [the local preview](http://127.0.0.1:8000/).

Game art © Grinding Gear Games. The Monk illustration comes from the [Path of Building community tree assets](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/tree/bad4982d1ea62cfdaab8c7ddc50628cd16ce2f81/src/TreeData/1_0). Decorative icons come from [RePoE](https://github.com/repoe-fork/poe2/tree/56a32ad5592b0867e89889d3e572b340333e0482/data/Art/2DArt/SkillIcons/4K). This is an unofficial fan project.
