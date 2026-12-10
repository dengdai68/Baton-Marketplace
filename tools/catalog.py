"""Validate the registry and build one Baton-importable directory per ZIP."""

import argparse
from html import escape
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import urlopen
import zipfile


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ".claude-plugin/marketplace.json"


def entries(catalog):
    plugins = catalog["plugins"]
    if not isinstance(plugins, list):
        raise ValueError("plugins must be an array")
    seen = set()
    for item in plugins:
        name = item["name"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", name) or name in seen:
            raise ValueError(f"Invalid or duplicate name: {name}")
        seen.add(name)
        source = item["source"]
        expected = {"source", "url", "sha"}
        if source.get("source") == "git-subdir":
            expected.add("path")
        if set(source) != expected:
            raise ValueError(f"{name}: unexpected or missing source fields")
        if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+\.git", source["url"]):
            raise ValueError(f"{name}: expected a GitHub HTTPS repository URL")
        if source["source"] not in {"url", "git-subdir"} or not re.fullmatch(r"[a-f0-9]{40}", source["sha"]):
            raise ValueError(f"{name}: expected a pinned Git source")
        if source["source"] == "git-subdir":
            path = source["path"]
            if any(p in {"", ".", ".."} for p in path.split("/")) or "\\" in path:
                raise ValueError(f"{name}: invalid repository subdirectory")
        if not item["description"].strip() or not item["license"].strip():
            raise ValueError(f"{name}: description and upstream license required")
        if set(item) - {"name", "description", "license", "source", "skills", "strict"}:
            raise ValueError(f"{name}: unexpected entry field")
        if ("skills" in item or "strict" in item) and (item.get("skills") != ["./SKILL.md"] or item.get("strict") is not False):
            raise ValueError(f"{name}: bare skills require strict=false and ./SKILL.md")
    return plugins


def verify_upstream(item):
    source = item["source"]
    repository = source["url"][len("https://github.com/"):-len(".git")]
    directory = source.get("path", "").strip("/")
    files = ["SKILL.md"] if item.get("skills") else [
        ".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "plugin.json"
    ]
    for filename in files:
        path = "/".join(part for part in (directory, filename) if part)
        url = f"https://raw.githubusercontent.com/{repository}/{source['sha']}/{quote(path)}"
        try:
            with urlopen(url, timeout=30) as response:
                if not response.read(1):
                    raise ValueError(f"{item['name']}: empty {path}")
                print(f"Verified {item['name']}: {path}")
                return
        except HTTPError as error:
            if error.code != 404:
                raise
    raise ValueError(f"{item['name']}: entry point missing at the pinned revision")


def update_readme(plugins):
    start, end = "<!-- catalog:start -->", "<!-- catalog:end -->"
    path = ROOT / "README.md"
    before, section = path.read_text(encoding="utf-8").split(start)
    _, after = section.split(end)
    lines = [f"## 可安装目录（{len(plugins)} 项）", "",
             "| 条目 | 类型 | 用途 | 固定版本源码 | 安装包 |",
             "| --- | --- | --- | --- | --- |"]
    for item in sorted(plugins, key=lambda entry: entry["name"]):
        source = item["source"]
        repo = source["url"].removesuffix(".git")
        owner_repo = repo.removeprefix("https://github.com/")
        subdir = quote(source.get("path", "").strip("/"))
        link = f"{repo}/tree/{source['sha']}" + (f"/{subdir}" if subdir else "")
        name = item["name"]
        kind = "Skill" if "skills" in item else "插件"
        description = escape(" ".join(item["description"].split())).replace("|", "&#124;")
        download = f"https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/{name}.zip"
        lines.append(f"| **{name}** | {kind} | {description} | [{owner_repo}]({link}) | [下载 ZIP]({download}) |")
    path.write_text(before + start + "\n\n" + "\n".join(lines) + "\n\n" + end + after, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write individual install ZIPs to this directory")
    parser.add_argument("--verify-upstream", action="store_true", help="check each new or changed entry point on GitHub")
    parser.add_argument("--previous", type=Path, help="previous manifest for incremental verification")
    parser.add_argument("--readme", action="store_true", help="refresh the public catalog table in README.md")
    args = parser.parse_args()
    output = args.output
    manifest = (ROOT / MANIFEST).read_bytes()
    if len(manifest) > 1024 * 1024:
        raise ValueError("Catalog exceeds Baton's 1 MiB manifest limit")
    catalog = json.loads(manifest)
    plugins = entries(catalog)
    if args.readme:
        update_readme(plugins)
    if args.verify_upstream:
        previous = json.loads(args.previous.read_bytes())["plugins"] if args.previous else []
        by_name = {item["name"]: item for item in previous}
        for item in plugins:
            if item != by_name.get(item["name"]):
                verify_upstream(item)
    if output:
        output.mkdir(parents=True, exist_ok=True)
        for item in plugins:
            name = item["name"]
            single = {**catalog, "plugins": [item]}
            with zipfile.ZipFile(output / f"{name}.zip", "w") as archive:
                member = zipfile.ZipInfo(f"{name}/{MANIFEST}")
                archive.writestr(member, json.dumps(single, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(plugins)} registered extensions")


if __name__ == "__main__":
    main()
