"""Validate the registry and build one Baton-importable directory per ZIP."""

import argparse
import json
from pathlib import Path
import re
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write individual install ZIPs to this directory")
    output = parser.parse_args().output
    manifest = (ROOT / MANIFEST).read_bytes()
    if len(manifest) > 1024 * 1024:
        raise ValueError("Catalog exceeds Baton's 1 MiB manifest limit")
    catalog = json.loads(manifest)
    plugins = entries(catalog)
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
