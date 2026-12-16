"""Download pinned PoE 2 data or explicitly refresh from upstream."""

import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

REPOS = {
    "repoe": "repoe-fork/poe2",
    "pob": "PathOfBuildingCommunity/PathOfBuilding-PoE2",
}


def digest(b):
    return hashlib.sha256(b).hexdigest()


def fetch(url, *args):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "3", *args, url])


def wanted(name, p):
    if name == "repoe":
        return p.startswith("data/") or p in (
            "version.txt",
            "exported-version.txt",
            "schema.txt",
        )
    return p.startswith(
        ("src/Data/", "src/TreeData/", "src/Modules/", "src/Classes/", "src/Export/")
    ) or p in ("LICENSE.md", "README.md", "CHANGELOG.md", "manifest.xml")


def extract(name, repo, sha, folder, archive):
    root = repo.split("/")[-1] + "-" + sha
    url = f"https://codeload.github.com/{repo}/tar.gz/{sha}"
    if not archive:
        archive = folder.parent / (root + ".tar.gz")
        fetch(url, "-o", str(archive))
    with tarfile.open(archive, "r|gz") as tar:
        for member in tar:
            if not member.isfile():
                continue
            prefix, _, part = member.name.partition("/")
            if prefix != root or Path(part).is_absolute() or ".." in Path(part).parts:
                raise ValueError(member.name)
            if wanted(name, part):
                path = folder / part
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as out:
                    shutil.copyfileobj(tar.extractfile(member), out)


def inventory(folder):
    h = hashlib.sha256()
    total = 0
    tables = {}
    count = 0
    for file in sorted(folder.rglob("*")):
        if not file.is_file():
            continue
        p = file.relative_to(folder).as_posix()
        b = file.read_bytes()
        total += len(b)
        count += 1
        sha = digest(b)
        h.update(f"{sha}  {p}\n".encode())
        if p.endswith(".json"):
            obj = json.loads(b)
            if p.count("/") == 1 or p.startswith("data/passive_skill_trees/"):
                tables[p] = {"sha256": sha, "entries": len(obj)}
    result = dict(files=count, bytes=total, tree_sha256=h.hexdigest())
    if tables:
        result["tables"] = tables
    return result


def catalog(folder, sha):
    b = (folder / "data/skill_gems.json").read_bytes()
    src = (
        f"https://raw.githubusercontent.com/{REPOS['repoe']}/{sha}/data/skill_gems.json"
    )
    gems = {
        k: dict(
            name=v["base_item"]["display_name"],
            **{
                f: v[f]
                for f in [
                    "gem_type",
                    "crafting_types",
                    "crafting_level",
                    "grants_skills",
                    "tags",
                ]
            },
        )
        for k, v in json.loads(b).items()
    }
    return (
        '{"source":"'
        + src
        + '",\n"source_sha256":"'
        + digest(b)
        + '",\n"gems":{\n'
        + ",\n".join(
            json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False)
            for k, v in sorted(gems.items())
        )
        + "\n}}\n"
    ).encode()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["restore", "check", "update", "verify"])
    ap.add_argument(
        "--archives",
        type=Path,
        help="Directory of predownloaded <repo>-<commit>.tar.gz files",
    )
    ap.add_argument("--repo", type=Path, help="Path to the poe2-kb checkout")
    args = ap.parse_args()
    cwd = Path.cwd()
    candidates = [args.repo.resolve()] if args.repo else [cwd, *cwd.parents]
    for checkout in candidates:
        data_dir = checkout / "data" / "1.0"
        manifest = data_dir / "sources.json"
        if manifest.is_file():
            break
    else:
        ap.error(
            "Cannot find data/1.0/sources.json. Run inside the checkout or pass --repo PATH."
        )
    old = json.loads(manifest.read_text()) if manifest.exists() else {}
    sources = {}
    if args.mode in ("restore", "verify") and not old:
        raise SystemExit("Missing sources.json")
    with tempfile.TemporaryDirectory(dir=data_dir, prefix=".sync-") as tmp:
        stage = Path(tmp)
        for name, repo in REPOS.items():
            prior = old.get("sources", {}).get(name, {})
            sha = prior.get("commit")
            if args.mode in ("update", "check"):
                head = json.loads(
                    fetch(f"https://api.github.com/repos/{repo}/commits/HEAD")
                )["sha"]
                print(name, sha, "->", head, flush=True)
                if args.mode == "check":
                    continue
                sha = head
            folder = (
                data_dir / "sources" / name if args.mode == "verify" else stage / name
            )
            if args.mode != "verify":
                archive = (
                    args.archives / (repo.split("/")[-1] + "-" + sha + ".tar.gz")
                    if args.archives
                    else None
                )
                extract(name, repo, sha, folder, archive)
            if name == "repoe":
                version = (folder / "exported-version.txt").read_text().strip()
                if not version.startswith("1.0."):
                    raise SystemExit(
                        f"{version} belongs in a separate release directory"
                    )
                gems = catalog(folder, sha)
            elif not (folder / "src/TreeData/1_0/tree.lua").is_file():
                raise SystemExit("Missing 1.0 tree")
            info = dict(
                repository="https://github.com/" + repo,
                commit=sha,
                archive=f"https://codeload.github.com/{repo}/tar.gz/{sha}",
                **inventory(folder),
            )
            if args.mode != "update" and info != prior:
                raise SystemExit(f"{name} differs from lock")
            print(name, info["files"], info["bytes"], flush=True)
            sources[name] = info
        if args.mode == "check":
            return
        if args.mode == "verify":
            if (
                gems != (data_dir / "gems.json").read_bytes()
                or version != old["version"]
            ):
                raise SystemExit("Catalog or version mismatch")
            return
        lock = dict(
            version=version,
            retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            sources=sources,
        )
        if args.mode == "restore" or old.get("sources") == sources:
            lock = old
        (stage / "gems.json").write_bytes(gems)
        (stage / "sources.json").write_text(json.dumps(lock, indent=2) + "\n")
        (data_dir / "sources").mkdir(exist_ok=True)
        paths = [Path("sources") / n for n in REPOS] + [
            Path("gems.json"),
            Path("sources.json"),
        ]
        backups = []
        installed = []
        try:
            for p in paths:
                dest = data_dir / p
                if dest.exists():
                    backup = stage / ("old-" + p.name)
                    dest.rename(backup)
                    backups.append((dest, backup))
                (stage / p.name).rename(dest)
                installed.append(dest)
        except BaseException:
            for dest in reversed(installed):
                dest.rename(stage / dest.name)
            for dest, backup in reversed(backups):
                backup.rename(dest)
            raise


if __name__ == "__main__":
    main()
