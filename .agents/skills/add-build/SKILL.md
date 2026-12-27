---
name: add-build
description: Add or update a Path of Exile 2 build in poe2-kb from a video, written guide, poe.ninja character, or planner export. Use when turning a discovery into a catalog entry or upgrading a reference into an archived guide.
---

# Add a PoE 2 build

Every build should have one searchable catalog entry and one detail page with the same metadata and source treatment, regardless of class or how it was discovered. Use the shared rendering in `scripts/site.py`; don't hand-edit `dist/`.

## YouTube source standard

For **every YouTube link used as a source or supplied for analysis**, retrieve and read the full original transcript, from the first timestamp to the last, before relying on any claim from the video. Use a transcript export or the original video's transcript panel. Do not substitute descriptions, chapter lists, partial captions, snippets, AI summaries, or third-party written recaps for the complete transcript. Creator-written guides, planners, in-game data and measured prices can corroborate the transcript; they cannot establish what the video said.

Record the reviewed video ID, date, coverage (first to last timestamp), and any relevant timestamps for key claims. If the full transcript is unavailable, say so; mark the source unverified and leave its substantive claims out of verified advice. Obvious discovery/exclusion candidates can be logged without a transcript, but cannot be treated as reviewed. If a transcript is auto-generated or translated, distinguish uncertain terms from game data. Do not publish full copyrighted transcript text; summarize in your own words and link to the original.

## Verify the build

1. Check the existing entries for this patch, class, ascendancy, character, and build. Update the existing entry for the same snapshot and keep its URL. Keep genuinely different variants or snapshots distinct. Don't treat a matching skill name alone as a duplicate.
2. Start with the original character, planner, creator's guide, or video. Record the patch, base class, ascendancy, original build title or character name, player/creator, stable slug, and exact source links. Summarize how the build plays in your own words. Link relevant video chapters when available. Distinguish the ranked character from demo footage and companion or leveling guides. Keep ranks tied to the source date; don't present them as live standings. Don't guess at missing data.
3. If two sources conflict, label what comes from each or keep the conflicting detail out. Don't substitute a similar planner for the specific character or version.

## Add it to the catalog

- **Reference only:** Give it a detail page, a short explanation, and source links. Clearly say there is no local planner export. `builds/1.0/leaderboard.json` is for the specific race video listed in that file. For a different source, keep its source data separate and reuse the shared catalog and detail rendering. Don't invent a rank or timestamp to fit the existing file.
- **Archived guide:** Use this when the exact planner export is available and verified. Follow the guide, index, and download conventions under `builds/<patch>/<collection>/`; `builds/1.0/chaula/` is the current example. Don't put a different class in the Chayula collection. Compare and Downloads include only archived snapshots with real matching exports. When upgrading a reference, keep the existing public URL and avoid duplicate cards.

## Verify the result

Run `uv run scripts/site.py`. Open the generated catalog and check that the build appears once under the right class, is searchable, and opens its detail page with working sources. For an archived guide, also verify the exact export link and the Compare entry. For a reference, verify it does not appear in Compare or Downloads. Report any source or planner you could not verify.
