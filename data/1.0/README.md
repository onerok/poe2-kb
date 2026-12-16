# PoE 2 build data · 1.0

[Source manifest](sources.json) records the game export version, retrieval time, upstream repositories, exact commits, download URLs, file counts, SHA-256 digests and top-level table sizes. The full source directories are local and Git-ignored. Keep personal edits outside `sources/` and the generated [gems.json](gems.json).

## Refresh from the repository root

uv and curl are sufficient. Allow roughly 3 GB of free space during a refresh for the archives, staged files and previous copy.

| Command | Effect |
|---|---|
| `uv run poe2-kb check` | Compare pinned commits with both upstream default branches without changing files. |
| `uv run poe2-kb restore` | Recreate the pinned snapshot, including the compact catalog. Check both trees against the manifest before replacing files. |
| `uv run poe2-kb update` | Download current upstream revisions, validate the JSON, regenerate the catalog and replace the local snapshot and manifest. |
| `uv run poe2-kb verify` | Recompute checksums and compare the catalog offline. |

Review changes to the manifest and gem catalog together after updating. The updater rejects RePoE releases outside 1.0. Path of Building tracks its own development branch and may lag or lead the client. Check its changelog before relying on a new mechanic. For a new major or minor game release, keep this snapshot pinned and create a separate version directory. Updates are manual.

## Where to look

[RePoE](https://repoe-fork.github.io/poe2/) supplies the complete exported data directory, version files and schema. Paths below are relative to `sources/repoe/data/`.

| Question | Files |
|---|---|
| Which skills does a gem grant? | `skill_gems.json`, `gem_tags.json`, `active_skill_types.json` |
| What changes with level? | `skills.json`, `cost_types.json`, `buffs.json` |
| What does a mechanic mean? | `keywords.json`, `stat_translations/`, `tag_details.json` |
| Which passives and ascendancies exist? | `passive_skill_trees/Default.json`, `ascendancies.json`, `characters.json` |
| What can roll on equipment? | `base_items.json`, `item_classes.json`, `mods.json`, `mods_by_base.json`, `augments.json`, `tags.json` |
| Which unique is this? | `uniques.json` for identity, Path of Building for explicit modifier text |
| What about encounters and Atlas progression? | `world_areas.json`, `default_monster_stats.json`, `passive_skill_trees/Atlas.json` |

For example, find Blade of Night in the catalog and follow its `grants_skills` IDs into `skills.json`. Inspect both `BladeOfNightPlayer` and `EngulfedInDarknessPlayer`. One gem can grant multiple effects. Skill records include non-player effects too. Table sizes count top-level entries, not playable skills or passive nodes.

[Path of Building Community](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) supplies complementary Lua data and calculation logic. Under `sources/pob/src/`, use `Data/Uniques/` for item text, `Data/Skills/` for skill models, `Data/Bosses.lua` and `Data/Spectres.lua` for enemies, `TreeData/1_0/tree.lua` for the release tree, and `Modules/Calc*.lua` for modelling assumptions. The snapshot includes Data, TreeData, Modules, Classes, Export, license, README, changelog and manifest. It is a reference subset of the application.

## Cross-checks

Use [PoE2DB dagger gem tiers](https://poe2db.tw/us/Daggers), [Archon of Chayula](https://poe2db.tw/us/Archon_of_Chayula) and [official patch notes](https://www.pathofexile.com/forum/view-forum/2212) for manual checks. These pages are external references. Live prices, character ladders and creator rotations are outside the two exports. Use timestamped build videos for actual skill choices.
