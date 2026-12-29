# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown==3.8.2", "beautifulsoup4==4.13.5"]
# ///
"""Render the guide library and check its local links before deployment."""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import json
import re
import shutil
from html import escape
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
from markdown import markdown

root = Path(__file__).resolve().parents[1]
src = root / "builds/1.0/chaula"
out = root / "dist"
repo = "https://github.com/onerok/poe2-kb"
crafting_root = root / "crafting/1.0"
crafting_guides = {
    "melee-gloves": (
        "+2 Melee Skill Gloves",
        "Campaign Sanguar Thread upgrade, endgame Life finish, and +2 with attack speed.",
    ),
    "physical-daggers": (
        "Budget Physical Dagger",
        "Lolcohol’s two-prefix Forgemark route, with dated costs and video timestamps.",
    ),
    "physical-swords": (
        "Physical Two-Handed Swords",
        "Three budgets, from two physical prefixes to +3 Attack Skills "
        "and a high-end hybrid finish.",
    ),
}
crafting_recipes = {
    "melee-gloves-cheap": "Cheap: Upgrade +1 Melee to +2",
    "melee-gloves-mid": "Mid: Endgame +2 Melee and Guaranteed Life",
    "melee-gloves-expensive": "Expensive: +2 Melee and Attack Speed",
    "physical-swords-cheap": "Cheap: Two Guaranteed Physical Prefixes",
    "physical-swords-mid": "Mid: Two Physical Prefixes and +3 Attack Skills",
    "physical-swords-expensive": "Expensive: High-Hit Eviscerate Sword",
}
crafting_articles = {**{slug: title for slug, (title, _) in crafting_guides.items()}, **crafting_recipes}
crafting_pages = {
    crafting_root / "league-crafting.md": "crafting.html",
    **{crafting_root / f"{slug}.md": f"crafting-{slug}.html" for slug in crafting_articles},
}
atlas_root = root / "atlas/1.0"
atlas_pages = {
    atlas_root / "suggested-atlas.md": "atlas.html",
    atlas_root / "ritual.md": "ritual.html",
    atlas_root / "abyss.md": "abyss.html",
    atlas_root / "city-expedition.md": "city-expedition.html",
}
article_pages = {**crafting_pages, **atlas_pages}
icons = dict(
    captainlance9="MonkBreachWalk",
    kosx="MonkVoidIllusion",
    misoxshiru="MonkLingeringIllusion",
    orhn="TwoHandDaggerDefaultSkill",
    firkz="DarkTempest",
    forefinger404="MonkHandOfChayula",
    korihor="ChaosBoltWeaponSkill",
    moxsy="ExpeditionFrostfireNova",
    kevlar="ViperStrike",
)
if out.exists():
    shutil.rmtree(out)
shutil.copytree(root / "site", out)
shutil.copytree(
    src / "downloads", out / "downloads", ignore=shutil.ignore_patterns("*.md")
)


def page(file, title, body, tab="Builds"):
    nav = "".join(
        f'<a href="{url}" '
        + ('aria-current="page"' if label == tab else "")
        + f">{label}</a>"
        for url, label in [
            ("index.html", "Builds"),
            ("leaderboard.html", "Leaderboard"),
            ("crafting.html", "Crafting"),
            ("atlas.html", "Atlas"),
            ("compare.html", "Compare"),
            ("downloads.html", "Downloads"),
        ]
    )
    (
        out / file
    ).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
 <meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} · PoE 2 Archive</title>
 <link rel="stylesheet" href="style.css"><script defer src="app.js"></script></head>
 <body><header><div class="wrap"><a class="brand" href="index.html"><svg width="29" height="34" viewBox="0 0 30 36" fill="none" stroke="currentColor"><path d="M15 1 28 18 15 35 2 18Z M15 7 22 18 15 29 8 18Z M1 18H29 M15 1V35"/><circle cx="15" cy="18" r="4" fill="currentColor"/></svg>PoE 2 Archive</a><nav>{nav}</nav><a class="git" href="{repo}">GitHub ↗</a></div></header>
 <main class="wrap">{body}</main><footer class="wrap">Unofficial Path of Exile 2 fan project · Game art © Grinding Gear Games · <a href="{repo}">Sources and credits ↗</a></footer></body></html>''')


def render(md, path):
    doc = BeautifulSoup(
        markdown(md, extensions=["tables", "toc", "md_in_html"]), "html.parser"
    )
    for a in doc.select("a[href]"):
        href = a["href"]
        parsed = urlsplit(href)
        if parsed.scheme:
            continue
        crafting_dst = (path.parent / parsed.path).resolve()
        if crafting_dst in article_pages:
            a["href"] = parsed._replace(path=article_pages[crafting_dst]).geturl()
            continue
        dst = (path.parent / href).resolve()
        if dst.suffix in (".xml", ".build"):
            a["href"] = str(dst.relative_to(src))
            a["download"] = dst.name
        elif dst.parent == src / "guides":
            a["href"] = dst.stem + ".html"
        elif dst == src / "downloads/README.md":
            a["href"] = "downloads.html"
        elif dst == src / "README.md":
            a["href"] = "chayula.html"
        elif dst == root / "README.md":
            a["href"] = "index.html"
        else:
            assert dst.is_file(), dst
            a["href"] = repo + "/blob/main/" + str(dst.relative_to(root))
    for table in doc.select("table"):
        table.wrap(doc.new_tag("div", attrs={"class": "scroll"}))
    return doc


roundup_path = src.parent / "perra.json"
roundup = json.loads(roundup_path.read_text()) if roundup_path.exists() else None
roundup_entries = {}
roundup_tag = ""
if roundup:
    roundup_tag = roundup["tag"]
    date.fromisoformat(roundup["published"])
    assert re.fullmatch(r"https://www\.youtube\.com/watch\?v=[A-Za-z0-9_-]{11}", roundup["video"]), "Invalid roundup video"
    for entry in roundup["builds"]:
        slug = entry["slug"]
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) and slug not in roundup_entries, slug
        assert type(entry["seconds"]) is int and entry["seconds"] >= 0, slug
        roundup_entries[slug] = entry


def article(file, title, doc, tab):
    entry = roundup_entries.get(Path(file).stem)
    if entry:
        stamp = entry["seconds"]
        url = escape(f"{roundup['video']}&t={stamp}s")
        sources = []
        for source_link in entry.get("sources", []):
            uri = urlsplit(source_link["url"])
            assert uri.scheme == "https" and uri.netloc, source_link
            sources.append(
                f'<li><a href="{escape(source_link["url"])}">{escape(source_link["label"])} ↗</a></li>'
            )
        extra = f'<ul class="source-links">{"".join(sources)}</ul>' if sources else ""
        doc.append(BeautifulSoup(
            f'<h2 id="roundup-source">{escape(roundup_tag)}</h2>'
            f'<p><a href="{url}">Watch video chapter ({stamp // 60}:{stamp % 60:02d}) ↗</a> · '
            f'<time datetime="{roundup["published"]}">{roundup["published"]}</time></p>{extra}',
            "html.parser",
        ))
    sections = "".join(
        f'<a href="#{h["id"]}">{h.get_text().split(" · ")[0]}</a>'
        for h in doc.select("h2")
    )
    page(
        file,
        title,
        f'<div class="layout"><aside><small>On this page</small>{sections}</aside><article>{doc}</article></div>',
        tab,
    )


@dataclass(frozen=True)
class Build:
    slug: str
    title: str
    player: str
    base_class: str
    ascendancy: str
    patch: str
    status: str
    snapshot: str
    summary: str
    search: str = ""
    icon: str | None = None

    @property
    def url(self):
        return self.slug + ".html"


def build_header(build):
    return f"""<div class="build-header">
<small>{escape(build.base_class)} / {escape(build.ascendancy)} / Patch {escape(build.patch)}</small>
<h1>{escape(build.title)}</h1>
<p class="meta">{escape(build.player)} · {escape(build.status)} · {escape(build.snapshot)}</p>
</div>"""


def build_card(build, group, id_attr=""):
    details = " / ".join((build.base_class, build.ascendancy))
    tag = roundup_tag if build.slug in roundup_entries else ""
    badge = f'<span class="build-tag">{escape(tag)}</span>' if tag else ""
    terms = " ".join(
        (
            build.title,
            build.player,
            details,
            build.patch,
            build.status,
            build.snapshot,
            build.summary,
            build.search,
            group,
            tag,
        )
    ).lower()
    icon = (
        f'<img class="build-icon" src="assets/{escape(build.icon)}.webp" alt="">'
        if build.icon
        else '<span class="build-icon" aria-hidden="true">◇</span>'
    )
    return f'''<a class="row" {id_attr} data-group="{escape(group)}" data-tag="{escape(tag)}" data-search="{escape(terms)}" href="{escape(build.url)}">
{icon}<span><small>{escape(details)}</small><b>{escape(build.title)}</b>{badge}</span>
<span class="creator">{escape(build.player)}</span><span class="stage">{escape(build.status)}<br>{escape(build.snapshot)}</span><span class="arrow" aria-hidden="true">→</span></a>'''


def catalog(title, cards, groups, description):
    filters = "".join(
        f'<button type="button" aria-pressed="{str(i == 0).lower()}">{escape(g)}</button>'
        for i, g in enumerate(["All", *groups])
    )
    return f"""<section class="library"><div class="toolbar"><h2>{escape(title)} <span id="count" aria-live="polite">{len(cards):02d}</span></h2>
<label><span aria-hidden="true">⌕</span><input type="search" placeholder="Search builds, skills or players" aria-label="Search builds"></label></div>
<p>{description}</p><div class="filters">{filters}</div>{"".join(cards)}
<p id="empty" hidden>No matching builds. Try another search or clear the filter.</p></section>"""


index = (src / "README.md").read_text()
downloads = src / "downloads/README.md"
build_urls = {
    slug: url
    for url, slug in re.findall(
        r"\[Source\]\((https://[^)]+)\) · \[Transcript\]\(\.\./([\w-]+)\.md\)",
        downloads.read_text(),
    )
}
archived = []
options = []
templates = []
groups = []
for slug in re.findall(r"\(guides/([\w-]+)\.md\)", index):
    path = src / "guides" / (slug + ".md")
    md = path.read_text()
    group = md.splitlines()[0].split(" / ")[1]
    if group not in groups:
        groups.append(group)
    title = md.splitlines()[2][2:]
    author, ascendancy, patch, stage = md.splitlines()[4].replace("**", "").split(" · ")
    icon = icons.get(slug.split("-")[0], "MonkBreachWalk")
    doc = render(md.replace("<details>", '<details markdown="1">'), path)
    build = Build(
        slug,
        title,
        author,
        "Monk",
        ascendancy,
        patch,
        "Archived guide",
        stage,
        md.splitlines()[6],
        " ".join(x.get_text(" ", strip=True) for x in doc.select("table,details")),
        icon,
    )
    heading = doc.select_one("h1")
    heading.find_next_sibling("p").decompose()
    heading.replace_with(BeautifulSoup(build_header(build), "html.parser").div)
    actions = doc.select_one("a[download]").parent
    actions["class"] = "actions"
    url = build_urls[slug]
    assert doc.find("a", href=url), f"Build source missing from {path}"
    view = doc.new_tag("a", href=url, target="_blank", rel="noopener")
    view.string = "View Build"
    actions.insert(0, view)
    article(slug + ".html", title, doc, "Builds")
    archived.append((build, group))
    options.append(f'<option value="{slug}">{author} · {title}</option>')
    skills = doc.select_one("table")
    names = sorted(set(tr.td.get_text() for tr in skills.select("tbody tr")))
    info = doc.select_one("h2[id^=passive]").find_all_next("p", limit=4)
    attrs = "".join(
        str(p)
        for p in info
        if p.strong and p.strong.text in ["Ascendancy", "Keystones"]
    )
    templates.append(
        f'''<template id="{slug}"><small>{stage}</small><h2><a href="{slug}.html">{title} ↗</a></h2><p>{escape(md.splitlines()[6])}</p><h3>Skills</h3><div class="chips">{"".join("<span>" + escape(n) + "</span>" for n in names)}</div>{attrs}<h3>Support links</h3>{skills}<h3>Equipment</h3>{doc.select_one("h2[id^=equipment]").find_next_sibling("p")}{doc.select("table")[1] if len(doc.select("table")) > 1 else ""}</template>'''
    )
assert len(archived) == len(list((src / "guides").glob("*.md")))
shared = render(
    "## What all nine exports share" + index.split("## What all nine exports share")[1],
    src / "README.md",
)

coverage = json.loads((src.parent / "leaderboard.json").read_text())
source = coverage["source"]
ranked = coverage["builds"]
published = date.fromisoformat(source["published"])
published_label = f"{published:%B} {published.day}, {published.year}"
assert [b["seconds"] for b in ranked] == sorted(b["seconds"] for b in ranked)
assert [b["overall_rank"] for b in ranked] == sorted(b["overall_rank"] for b in ranked)
assert len({b["class"] for b in ranked}) == len(ranked), (
    "Duplicate class in race spotlight"
)


def chapter_link(entry):
    stamp = entry["seconds"]
    video = escape(f"{source['video']}&t={stamp}s")
    return f'<a href="{video}">Video chapter ({stamp // 60}:{stamp % 60:02d}) ↗</a>'


featured = []
slugs = {build.slug for build, _ in archived}
for entry in ranked:
    slug = entry["slug"]
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) and slug not in slugs, slug
    slugs.add(slug)
    assert all(urlsplit(entry[key]).scheme == "https" for key in ("profile", "guide"))
    build = Build(
        slug,
        entry["build"],
        entry["player"],
        entry["class"],
        entry["ascendancy"],
        source["patch"],
        "Leaderboard reference",
        f"#{entry['overall_rank']} overall",
        entry["summary"],
    )
    featured.append(build)
    breadcrumb = f'<p><a href="index.html">Build library</a> / <a href="leaderboard.html#{build.slug}">Leaderboard spotlight</a></p>'
    links = f'''<ul class="source-links">
    <li><a href="{escape(entry["profile"])}">Ranked character ↗</a></li>
    <li><a href="{escape(entry["guide"])}">{escape(entry["guide_label"])} ↗</a></li>
    <li>{chapter_link(entry)}</li>
    </ul>'''
    body = f"""{breadcrumb}{build_header(build)}
    <h2 id="how-it-works">How it works</h2><p>{escape(build.summary)}</p>
    <h2 id="sources">Sources and planner status</h2>
    <p>Rank as reported by {escape(source["publisher"])} on {published_label}, not a live standing. There is no local planner export for this entry. The companion guide can differ from the ranked character.</p>{links}"""
    article(
        build.url,
        f"{build.title} · {build.ascendancy}",
        BeautifulSoup(body, "html.parser"),
        "Builds",
    )

references = []
reference_entries = json.loads((src.parent / "references.json").read_text())
reference_by_slug = {entry["slug"]: entry for entry in reference_entries}
for entry in reference_entries:
    slug = entry["slug"]
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) and slug not in slugs, slug
    slugs.add(slug)
    linked_sources = [
        ("video", entry["video_title"]),
        ("guide", entry.get("guide_label", "Creator’s written guide")),
    ]
    if entry.get("planner"):
        linked_sources.append(("planner", "Creator’s PoB snapshot"))
    if entry.get("profile"):
        linked_sources.append(("profile", "Live character: " + entry["character"]))
    if entry.get("patch_notes"):
        linked_sources.append(("patch_notes", "Official patch notes"))
    for key, _ in linked_sources:
        uri = urlsplit(entry[key])
        assert uri.scheme == "https" and uri.netloc, (slug, key)
    posted = date.fromisoformat(entry["published"])
    build = Build(
        slug, entry["title"], entry["player"], entry["class"], entry["ascendancy"],
        entry["patch"], "Creator reference", entry["stage"], entry["summary"],
        " ".join([entry.get("character", ""), entry["video_title"], *entry.get("aliases", []), *entry["notes"]]),
    )
    references.append(build)
    notes = "".join(f"<p>{escape(note)}</p>" for note in entry["notes"])
    discord_updates = []
    for update in sorted(entry.get("discord_updates", []), key=lambda item: item["date"], reverse=True):
        update_date = date.fromisoformat(update["date"])
        public_sources = []
        for public_source in update.get("sources", []):
            uri = urlsplit(public_source["url"])
            assert uri.scheme == "https" and uri.netloc, (slug, public_source)
            public_sources.append(
                f'<li><a href="{escape(public_source["url"])}">{escape(public_source["label"])} ↗</a></li>'
            )
        source_list = (
            f'<ul class="source-links">{"".join(public_sources)}</ul>' if public_sources else ""
        )
        discord_updates.append(
            f'<h3>{escape(update["title"])}</h3>'
            f'<small><time datetime="{update_date.isoformat()}">{update_date:%B} {update_date.day}, {update_date.year}</time></small>'
            f'<p>{escape(update["summary"])}</p>{source_list}'
        )
    discord_section = (
        '<h2 id="latest-from-discord">Latest from Discord</h2>'
        '<p>Gameplay takeaways from the community. Experimental setups may change before they make it into the written guide.</p>'
        + "".join(discord_updates)
        if discord_updates else ""
    )
    links = "".join(
        f'<li><a href="{escape(entry[key])}">{escape(label)} ↗</a></li>'
        for key, label in linked_sources
    )
    chapters = []
    stamps = set()
    for chapter in entry["chapters"]:
        stamp = chapter["seconds"]
        assert type(stamp) is int and stamp >= 0 and stamp not in stamps, (slug, stamp)
        stamps.add(stamp)
        link = escape(f"{entry['video']}&t={stamp}s")
        chapters.append(f'<li><a href="{link}">{stamp // 60}:{stamp % 60:02d} · {escape(chapter["title"])} ↗</a></li>')
    chapter_section = (
        f'<h2 id="video-chapters">Video chapters</h2><ul class="source-links">{"".join(chapters)}</ul>'
        if chapters else ""
    )
    comparison_source = src.parent / "comparisons" / f"{slug}.md"
    comparison = (
        str(render(comparison_source.read_text(), comparison_source))
        if comparison_source.is_file() else ""
    )
    related = ""
    if other := entry.get("comparison_with"):
        counterpart = reference_by_slug[other]
        label = (
            f"Compare against {counterpart['player']} · {counterpart['title']}"
            if comparison else f"Compare with {counterpart['player']} · {counterpart['title']}"
        )
        related = f'<p><a href="{escape(other)}.html">{escape(label)} →</a></p>'
    planner_status = (
        "The planner is linked externally; there is no local export for this entry."
        if entry.get("planner")
        else "Use the external written guide’s variant planners. There is no local planner export for this entry."
    )
    body = f"""<p><a href="index.html">Build library</a> / Creator reference</p>
    {build_header(build)}
    <h2 id="how-it-works">How it works</h2><p>{escape(build.summary)}</p>
    {related}
    <h2 id="before-you-invest">Before you invest</h2>{notes}
    {comparison}
    {discord_section}
    <h2 id="sources">Sources and planner status</h2>
    <p>Guide video published <time datetime="{posted.isoformat()}">{posted:%B} {posted.day}, {posted.year}</time>.
    {planner_status}</p>
    <ul class="source-links">{links}</ul>
    {chapter_section}"""
    article(build.url, f"{build.title} · {build.ascendancy}", BeautifulSoup(body, "html.parser"), "Builds")

roundup_builds = []
for slug, entry in roundup_entries.items():
    if slug in slugs:
        continue
    guide = entry.get("guide")
    if guide:
        uri = urlsplit(guide)
        assert uri.scheme == "https" and uri.netloc, (slug, guide)
    links = (
        f'<p><a href="{escape(guide)}">Creator’s guide ↗</a></p>' if guide else ""
    )
    build = Build(
        slug, entry["title"], entry["player"],
        entry["class"], entry["ascendancy"], entry.get("patch", "1.0"),
        "Roundup reference", roundup["published"], entry["summary"],
    )
    roundup_builds.append(build)
    slugs.add(slug)
    body = (
        '<p><a href="index.html">Build library</a> / Roundup reference</p>'
        + build_header(build)
        + f'<h2 id="how-it-works">How it works</h2><p>{escape(build.summary)}</p>'
        + '<h2 id="sources">Sources and planner status</h2>'
        + '<p>This entry is a video reference. There is no local planner export.</p>'
        + links
    )
    article(build.url, f"{build.title} · {build.ascendancy}", BeautifulSoup(body, "html.parser"), "Builds")

all_builds = sorted(
    [b for b, _ in archived] + featured + references + roundup_builds,
    key=lambda b: (b.base_class, b.ascendancy, b.title.casefold(), b.slug),
)
classes = sorted({b.base_class for b in all_builds})
builds_by_slug = {build.slug: build for build in all_builds}
favorite_slugs = json.loads((src.parent / "favorites.json").read_text())
assert len(favorite_slugs) == len(set(favorite_slugs)), "Duplicate favorite build"
favorites = (
    '<section class="favorites" id="favorite-builds" aria-labelledby="favorite-builds-title">'
    '<h2 id="favorite-builds-title">Favorite Builds</h2>'
    + "".join(build_card(builds_by_slug[slug], builds_by_slug[slug].base_class) for slug in favorite_slugs)
    + "</section>"
    if favorite_slugs else ""
)
page(
    "index.html",
    "Build library",
    f"""<section class="hero"><div class="art"></div><div><small>Path of Exile 2 / Patch 1.0</small>
<h1>Build library</h1><p>Find builds by class or ascendancy. Every entry has a build page and links back to its sources.</p></div></section>
<div class="library-links"><a href="chayula.html">Chayula dagger collection →</a>
<a href="leaderboard.html">Leaderboard spotlight →</a>
<a href="crafting.html">League Crafting →</a>
<a href="atlas.html">Suggested Atlas setup →</a>
<a href="ritual.html">Ritual farming guide →</a>
<a href="abyss.html">Abyss farming guide →</a>
<a href="skadoosh-roaming-sandstorm.html">Sandblast: Skadoosh vs. Phylaris →</a></div>"""
    + favorites
    + catalog(
        "All builds",
        [build_card(b, b.base_class) for b in all_builds],
        classes + ([roundup_tag] if roundup_entries else []),
        "Archived guides include local planner exports. Reference entries link to their original videos, guides or character snapshots.",
    ),
)
page(
    "leaderboard.html",
    "Leaderboard spotlight",
    f"""<section class="sub"><small>Patch {escape(source["patch"])} / External sources</small>
<h1>Leaderboard spotlight</h1><p>One featured build per class from the <a href="{escape(source["video"])}">{escape(source["publisher"])} race recap ↗</a>, published <time datetime="{escape(source["published"])}">{published_label}</time>. These are the video’s ranks, not live standings.</p></section>"""
    + catalog(
        "Featured builds",
        [build_card(b, b.base_class, f'id="{b.slug}"') for b in featured],
        sorted({b.base_class for b in featured}),
        'Open a build for its source links and video chapter. For local planner exports, see the <a href="chayula.html">Chayula dagger collection</a>.',
    ),
    "Leaderboard",
)
page(
    "chayula.html",
    "Acolyte of Chayula",
    f"""<section class="hero"><div class="art"></div><div><small>Path of Exile 2 / Monk / Patch 1.0</small><h1>Acolyte of Chayula</h1><p>Explore {len(archived)} dagger builds, compare their skill setups and download the planner files.</p></div></section>"""
    + catalog(
        "Dagger builds",
        [build_card(b, group) for b, group in archived],
        groups,
        'Looking for a bow build? See <a href="ice-shot-chayula.html">Ice Shot Chayula</a>.',
    )
    + f'<article class="notes">{shared}</article>',
)
page(
    "compare.html",
    "Compare builds",
    f"""<section class="sub"><small>Chayula dagger collection / 1.0</small><h1>Compare builds</h1><p>Choose two archived Chayula snapshots. Gold highlights skills both builds use.</p></section><div class="pair">{"".join(f'<div><select aria-label="Build {i}">{"".join(options)}</select><div class="result"></div></div>' for i in [1, 2])}</div>{"".join(templates)}""",
    "Compare",
)
article(
    "downloads.html", "Downloads", render(downloads.read_text(), downloads), "Downloads"
)
crafting = crafting_root / "league-crafting.md"
crafting_doc = render(crafting.read_text(), crafting)


def crafting_guide_link(slug, title, summary):
    page_url = crafting_pages[crafting_root / f"{slug}.md"]
    recipe_links = []
    for recipe_slug, recipe_title in crafting_recipes.items():
        if recipe_slug.rpartition("-")[0] == slug:
            recipe_url = crafting_pages[crafting_root / f"{recipe_slug}.md"]
            label = recipe_title.partition(":")[0]
            recipe_links.append(f'<li><a href="{recipe_url}">{escape(label)}</a></li>')
    recipes = f'<ul>{"".join(recipe_links)}</ul>' if recipe_links else ""
    return f'<li><a href="{page_url}">{escape(title)}</a>: {escape(summary)}{recipes}</li>'


guide_links = "".join(
    crafting_guide_link(slug, title, summary)
    for slug, (title, summary) in crafting_guides.items()
)
crafting_doc.h1.insert_after(BeautifulSoup(
    f'<h2 id="item-guides">Item guides</h2><ul>{guide_links}</ul>',
    "html.parser",
))
article("crafting.html", "League Crafting", crafting_doc, "Crafting")
for slug, title in crafting_articles.items():
    guide = crafting_root / f"{slug}.md"
    article(crafting_pages[guide], title, render(guide.read_text(), guide), "Crafting")
atlas = atlas_root / "suggested-atlas.md"
article("atlas.html", "Suggested Atlas Setup", render(atlas.read_text(), atlas), "Atlas")
ritual = atlas_root / "ritual.md"
article("ritual.html", "Ritual Farming", render(ritual.read_text(), ritual), "Atlas")
abyss = atlas_root / "abyss.md"
article("abyss.html", "Abyss Farming", render(abyss.read_text(), abyss), "Atlas")
city_expedition = atlas_root / "city-expedition.md"
article("city-expedition.html", "City Expedition", render(city_expedition.read_text(), city_expedition), "Atlas")
pages = {
    path.name: BeautifulSoup(path.read_text(), "html.parser")
    for path in out.glob("*.html")
}
for path, doc in pages.items():
    for link in doc.select("[href],[src]"):
        url = urlsplit(link.get("href") or link["src"])
        if not url.scheme:
            assert not url.path or (out / url.path).is_file(), (path, url.path)
            if url.fragment:
                target = pages[url.path] if url.path else doc
                assert target.find(id=url.fragment), (path, url.path, url.fragment)
print(
    f"Checked {len(archived)} archived guides, {len(ranked)} leaderboard builds, {len(references)} creator references, {len(roundup_builds)} roundup references, and all local links."
)
