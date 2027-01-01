"""Validate the registry and build one Baton-importable directory per ZIP."""

import argparse
from html import escape
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import urlopen
import zipfile


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "marketplace.json"
LEGACY_MANIFEST = ".claude-plugin/marketplace.json"


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def entries(catalog):
    if type(catalog.get("schemaVersion")) is not int or catalog["schemaVersion"] != 1:
        raise ValueError("Expected Baton marketplace schemaVersion 1")
    plugins = catalog["entries"]
    if not isinstance(plugins, list):
        raise ValueError("entries must be an array")
    seen = set()
    for item in plugins:
        name = item["name"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", name) or name in seen:
            raise ValueError(f"Invalid or duplicate name: {name}")
        seen.add(name)
        source = item["source"]
        fields = {"type", "url", "commit"}
        if not fields <= set(source) <= fields | {"path"}:
            raise ValueError(f"{name}: unexpected or missing source fields")
        if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+\.git", source["url"]):
            raise ValueError(f"{name}: expected a GitHub HTTPS repository URL")
        if source["type"] != "git" or not re.fullmatch(r"[a-f0-9]{40}", source["commit"]):
            raise ValueError(f"{name}: expected a pinned Git source")
        if "path" in source:
            path = source["path"]
            if any(p in {"", ".", ".."} for p in path.split("/")) or "\\" in path:
                raise ValueError(f"{name}: invalid repository subdirectory")
        if not item["description"].strip() or not item["license"].strip():
            raise ValueError(f"{name}: description and upstream license required")
        if set(item) != {"name", "description", "license", "source", "kind"}:
            raise ValueError(f"{name}: unexpected entry field")
        if item["kind"] not in {"plugin", "skill"}:
            raise ValueError(f"{name}: expected plugin or skill")
    return plugins


def legacy_catalog(catalog, plugins):
    result = []
    for item in plugins:
        git = item["source"]
        source = {"source": "git-subdir" if "path" in git else "url", "url": git["url"]}
        if "path" in git:
            source["path"] = git["path"]
        source["sha"] = git["commit"]
        entry = {key: item[key] for key in ("name", "description", "license")}
        entry["source"] = source
        if item["kind"] == "skill":
            entry.update(strict=False, skills=["./SKILL.md"])
        result.append(entry)
    return {"name": catalog["name"], "owner": catalog["owner"], "plugins": result}


def verify_upstream(item):
    source = item["source"]
    repository = source["url"][len("https://github.com/"):-len(".git")]
    directory = source.get("path", "").strip("/")
    files = ["SKILL.md"] if item["kind"] == "skill" else [
        ".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "plugin.json"
    ]
    for filename in files:
        path = "/".join(part for part in (directory, filename) if part)
        url = f"https://raw.githubusercontent.com/{repository}/{source['commit']}/{quote(path)}"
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
        link = f"{repo}/tree/{source['commit']}" + (f"/{subdir}" if subdir else "")
        name = item["name"]
        kind = "Skill" if item["kind"] == "skill" else "插件"
        description = escape(" ".join(item["description"].split())).replace("|", "&#124;")
        download = f"https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/{name}.zip"
        lines.append(f"| **{name}** | {kind} | {description} | [{owner_repo}]({link}) | [下载 ZIP]({download}) |")
    path.write_text(before + start + "\n\n" + "\n".join(lines) + "\n\n" + end + after, encoding="utf-8")


def validate_stdio(item):
    name = item["name"]
    if (set(item) - {"name", "description", "type", "version", "platform", "path", "command", "args"}
            or name in ("constructor", "prototype")
            or not re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", item.get("version", "0.0.0"))):
        raise ValueError("Invalid stdio declaration")
    common = {k: item[k] for k in ("path", "command", "args") if k in item}
    variants = item.get("platform")
    if variants in (None, "", {}):
        variants = {"default": common}
    elif common or not isinstance(variants, dict):
        raise ValueError("Use platform.default for a shared fallback")
    for key, plan in variants.items():
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)?", key) or not isinstance(plan, dict):
            raise ValueError("Invalid platform plan")
        if "command" in plan:
            args = plan.get("args", [])
            if (set(plan) - {"command", "args"} or not isinstance(plan["command"], str)
                    or not plan["command"].strip() or chr(0) in plan["command"] or not isinstance(args, list)
                    or not all(isinstance(arg, str) and chr(0) not in arg for arg in args)):
                raise ValueError("Expected stdio command and string arguments")
            continue
        folder = plan.get("path", name)
        if set(plan) - {"path"} or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", folder):
            raise ValueError("Invalid installer folder")
        directory = ROOT / "local" / folder
        for filename in ("install.sh", "start.sh", "mcp.json"):
            path = directory / filename
            if path.resolve() != path or not path.is_file() or not 0 < path.stat().st_size <= 128 * 1024:
                raise ValueError(f"Missing or invalid installer file {path}")
        config = json.loads((directory / "mcp.json").read_bytes())
        args = config.get("mcpServers", {}).get(name, {}).get("args")
        if (not isinstance(args, list) or not all(isinstance(a, str) and chr(0) not in a for a in args)
                or config != {"mcpServers": {name: {"type": "stdio", "command": "start.sh", "args": args}}}):
            raise ValueError("Expected one matching local stdio MCP")


def validate_mcps():
    raw = (ROOT / "mcps.json").read_bytes()
    if len(raw) > 1024 * 1024:
        raise ValueError("MCP manifest exceeds 1 MiB")
    data = json.loads(raw)
    if data.get("schemaVersion") != 1 or not isinstance(data.get("entries"), list):
        raise ValueError("Invalid MCP manifest")
    if "local" in data:
        raise ValueError("Use entries with type stdio")
    names, endpoints = set(), {}
    for item in data["entries"]:
        name, description = item.get("name"), item.get("description")
        if (not isinstance(name, str) or name in names or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", name)
                or not isinstance(description, str) or len(description) > 500):
            raise ValueError("Invalid or duplicate MCP name or description")
        names.add(name)
        if item.get("type") == "stdio":
            validate_stdio(item)
            continue
        url = item.get("url")
        if (item.get("type", "http") != "http" or set(item) - {"name", "description", "type", "url"}
                or not isinstance(url, str) or not re.fullmatch(r"https://[^/?#@\s]+(?:/[^?#\s]*)?", url)
                or not urlsplit(url).hostname):
            raise ValueError("Expected public HTTPS endpoint")
        endpoints[name] = url
    providers = data.get("oauthProviders", {})
    if not isinstance(providers, dict) or any(
        provider != "github-device" or endpoints.get(name) not in
        ("https://api.githubcopilot.com/mcp", "https://api.githubcopilot.com/mcp/")
        for name, provider in providers.items()
    ):
        raise ValueError("Invalid MCP OAuth provider binding")
    print(f"{len(names)} registered MCP servers")


def main():
    validate_mcps()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write individual install ZIPs to this directory")
    parser.add_argument("--verify-upstream", action="store_true", help="check each new or changed entry point on GitHub")
    parser.add_argument("--previous", type=Path, help="previous manifest for incremental verification")
    parser.add_argument("--readme", action="store_true", help="refresh the public catalog table in README.md")
    parser.add_argument("--write-legacy", action="store_true", help="regenerate the manifest read by earlier Baton clients")
    args = parser.parse_args()
    output = args.output
    manifest = (ROOT / MANIFEST).read_bytes()
    if len(manifest) > 1024 * 1024:
        raise ValueError("Catalog exceeds Baton's 1 MiB manifest limit")
    catalog = json.loads(manifest)
    plugins = entries(catalog)
    legacy = ROOT / LEGACY_MANIFEST
    expected_legacy = json_text(legacy_catalog(catalog, plugins))
    if args.write_legacy:
        legacy.parent.mkdir(parents=True, exist_ok=True)
        legacy.write_text(expected_legacy, encoding="utf-8")
    elif not legacy.is_file() or legacy.read_text(encoding="utf-8") != expected_legacy:
        raise ValueError("Legacy manifest is out of date. Run python3 tools/catalog.py --write-legacy")
    if args.readme:
        update_readme(plugins)
    if args.verify_upstream:
        previous = entries(json.loads(args.previous.read_bytes())) if args.previous else []
        by_name = {item["name"]: item for item in previous}
        for item in plugins:
            if item != by_name.get(item["name"]):
                verify_upstream(item)
    if output:
        output.mkdir(parents=True, exist_ok=True)
        for item in plugins:
            name = item["name"]
            single = {**catalog, "entries": [item]}
            with zipfile.ZipFile(output / f"{name}.zip", "w") as archive:
                archive.writestr(zipfile.ZipInfo(f"{name}/{MANIFEST}"), json_text(single))
                archive.writestr(zipfile.ZipInfo(f"{name}/{LEGACY_MANIFEST}"), json_text(legacy_catalog(catalog, [item])))
    print(f"{len(plugins)} registered extensions")


if __name__ == "__main__":
    main()
