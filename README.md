# Path of Exile 2 build library

## 1.0

[Acolyte of Chayula · Daggers](builds/1.0/chaula/README.md)

Nine guides compare rotations, gem links, gear and passive trees. Each page links to the exact planner file used for the comparison.

| Start here | Guide |
| --- | --- |
| Level with Shades and carry them into maps | [MisoxShiru’s Eclipse progression](builds/1.0/chaula/guides/misoxshiru-eclipse-shades.md) |
| Try Decay with rare daggers | [Korihor’s level 88 setup](builds/1.0/chaula/guides/korihor-ethereal-knives-decay.md) |
| Build around poison and Impale | [Kevlar Peterson’s Viper Strike](builds/1.0/chaula/guides/kevlar-peterson-poison-daggers.md) |

## Game data

[Data guide and refresh instructions](data/1.0/README.md) · [Pinned sources](data/1.0/sources.json) · [Gem catalog](data/1.0/gems.json)

Run `uv run poe2-kb restore` after cloning to populate the local source directories. Run `uv run poe2-kb check` to check for newer upstream commits.

Install the CLI once with `uv tool install --editable .` to use `poe2-kb verify` from anywhere in this checkout. From another directory, use `poe2-kb verify --repo /path/to/poe2-kb`.
