"""Refresh seven packages on the existing unpublished PNAM Player 0.5.6 draft."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

REPO = os.environ["GITHUB_REPOSITORY"]
SHA = os.environ["GITHUB_SHA"]
RELEASE_ID = 459695606
PREFIX = "PNAM-Player-0.5.6-"
SUFFIXES = (
    "Windows-Standalone.zip", "Windows-VST3.zip",
    "macOS-Standalone.zip", "macOS-VST3.zip", "macOS-AU.zip",
    "Linux-x86_64-Standalone.tar.gz", "Linux-x86_64-VST3.tar.gz",
)
NAMES = {PREFIX + suffix for suffix in SUFFIXES}
BASE = f"repos/{REPO}"
SHORT = SHA[:12]


def api(path, method="GET", payload=None):
    command = ["gh", "api", "--method", method, f"{BASE}/{path}"]
    if payload is not None:
        command += ["--input", "-"]
    result = subprocess.run(
        command, input=json.dumps(payload) if payload is not None else None,
        text=True, capture_output=True, check=True,
    )
    return json.loads(result.stdout) if result.stdout.strip() else None


def draft():
    release = api(f"releases/{RELEASE_ID}")
    assert release["draft"] and release["name"] == "PNAM Player 0.5.6"
    assert release["tag_name"] == "v0.5.6" or release["tag_name"].startswith("untagged-")
    assert api("git/ref/heads/main")["object"]["sha"] == SHA, "Refusing stale build"
    return release


def rename(asset, name):
    return api(f"releases/assets/{asset['id']}", "PATCH", {"name": name})


def delete(asset):
    api(f"releases/assets/{asset['id']}", "DELETE")


def digest(path):
    with path.open("rb") as stream:
        return "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest()


def verify(asset, path):
    assert asset["state"] == "uploaded" and asset["size"] == path.stat().st_size
    assert asset.get("digest") == digest(path), f"Digest mismatch: {path.name}"


def main():
    assert "project(NamParametricPlugin VERSION 0.5.6)" in Path("CMakeLists.txt").read_text()
    paths = {name: Path("packages") / name for name in NAMES}
    for path in paths.values():
        assert path.is_file() and path.stat().st_size > 0, path
    release = draft()
    existing = {a["name"]: a for a in release["assets"]}
    assert NAMES <= existing.keys(), "Existing draft must have all seven original packages"
    staged = {}
    for name in sorted(NAMES):
        staged_name = name + ".staged-" + SHORT
        previous = existing.get(staged_name)
        if previous is not None:
            try:
                verify(previous, paths[name])
                staged[name] = previous
                continue
            except AssertionError:
                delete(previous)
        subprocess.run([
            "curl", "--fail-with-body", "--silent", "--show-error",
            "--retry", "3", "--retry-delay", "5", "--max-time", "900",
            "-H", f"Authorization: Bearer {os.environ['GH_TOKEN']}",
            "-H", "Content-Type: application/octet-stream",
            "--data-binary", "@" + str(paths[name]),
            f"https://uploads.github.com/{BASE}/releases/{RELEASE_ID}/assets?name={staged_name}",
        ], check=True, stdout=subprocess.DEVNULL)
        assets = {a["name"]: a for a in draft()["assets"]}
        staged[name] = assets[staged_name]
        verify(staged[name], paths[name])
    release = draft()
    assets = {a["name"]: a for a in release["assets"]}
    expected = NAMES | {name + ".staged-" + SHORT for name in NAMES}
    assert set(assets) == expected, "Unexpected draft assets; originals retained"
    backups = {}
    promoted = {}
    try:
        # Keep all old assets until replacement and notes update succeed.
        for name in sorted(NAMES):
            backups[name] = rename(assets[name], name + ".backup-" + SHORT)
            promoted[name] = rename(staged[name], name)
            verify(promoted[name], paths[name])
        current = draft()
        assert {a["name"]: a["id"] for a in current["assets"] if a["name"] in NAMES} == {
            name: promoted[name]["id"] for name in NAMES
        }
        api(f"releases/{RELEASE_ID}", "PATCH", {
            "target_commitish": SHA, "draft": True,
            "body": Path("docs/release-0.5.6.md").read_text(),
        })
        assert draft()["target_commitish"] == SHA
    except Exception:
        for name in reversed(sorted(backups)):
            if name in promoted:
                rename(promoted[name], name + ".staged-" + SHORT)
            rename(backups[name], name)
        raise
    for asset in backups.values():
        delete(asset)
    release = draft()
    assert release["target_commitish"] == SHA
    assert {a["name"] for a in release["assets"]} == NAMES
    for asset in release["assets"]:
        verify(asset, paths[asset["name"]])
    print("Verified seven packages and release notes; release remains draft.")


if __name__ == "__main__":
    main()
