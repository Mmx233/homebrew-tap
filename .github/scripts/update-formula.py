"""Update a binary formula from its latest published GitHub release."""

import argparse
import json
import os
import re
import subprocess
from pathlib import Path


PLATFORMS = {"darwin_amd64", "darwin_arm64", "linux_amd64", "linux_arm64"}
VERSION = r"v?[0-9]+\.[0-9]+\.[0-9]+"
RELEASE_SOURCE = re.compile(
    r'^(?P<indent> +)url "https://github\.com/'
    r'(?P<repo>[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)/releases/download/'
    rf'(?P<tag>{VERSION})/'
    r'(?P<asset>[a-zA-Z0-9_.-]+_(?P<platform>(?:darwin|linux)_(?:amd64|arm64))\.tar\.gz)"\n'
    r'(?P=indent)sha256 "[a-f0-9]{64}"$',
    re.MULTILINE,
)


def version_parts(tag):
    if not re.fullmatch(VERSION, tag):
        raise ValueError(f"Unsupported release tag: {tag!r}")
    return tuple(int(part) for part in tag.removeprefix("v").split("."))


def update_formula(path):
    contents = path.read_text(encoding="utf-8")
    sources = list(RELEASE_SOURCE.finditer(contents))
    platforms = {match["platform"] for match in sources}
    if len(sources) != len(PLATFORMS) or platforms != PLATFORMS:
        raise ValueError("Expected one release URL and SHA-256 pair for each macOS and Linux platform")

    releases = {(match["repo"], match["tag"]) for match in sources}
    if len(releases) != 1:
        raise ValueError("Platform assets must use the same upstream repository and release tag")

    repository, old_tag = releases.pop()
    response = subprocess.run(
        ["gh", "api", f"repos/{repository}/releases/latest"],
        check=True,
        capture_output=True,
        text=True,
    )
    release = json.loads(response.stdout)
    new_tag = release["tag_name"]
    if version_parts(new_tag) <= version_parts(old_tag):
        print(f"{path.stem}: current {old_tag}, latest {new_tag}.")
        return None

    assets = {asset["name"]: asset for asset in release["assets"]}
    digests = {}
    release_url = f"https://github.com/{repository}/releases/download/{new_tag}"
    for match in sources:
        name = match["asset"]
        if name not in assets:
            raise ValueError(f"{repository} {new_tag} is missing release asset {name}")
        digest = assets[name].get("digest") or ""
        if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
            raise ValueError(f"{repository} {new_tag} has no valid SHA-256 digest for {name}")
        digests[name] = digest.removeprefix("sha256:")

    def replace_source(match):
        indent = match["indent"]
        asset = match["asset"]
        return (
            f'{indent}url "{release_url}/{asset}"\n'
            f'{indent}sha256 "{digests[asset]}"'
        )

    updated = RELEASE_SOURCE.sub(replace_source, contents)
    path.write_text(updated, encoding="utf-8")
    print(f"{path.stem}: updated {old_tag} to {new_tag}.")
    return new_tag


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formula", type=Path)
    args = parser.parse_args()
    try:
        tag = update_formula(args.formula)
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"{args.formula}: {error.stderr.strip() or error}\n")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{args.formula}: {error}\n")

    output = os.environ.get("GITHUB_OUTPUT")
    if tag and output:
        with open(output, "a", encoding="utf-8") as stream:
            print(f"tag={tag}", file=stream)


if __name__ == "__main__":
    main()
