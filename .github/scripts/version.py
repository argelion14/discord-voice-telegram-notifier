"""Compute the next stable release from the checked-out history."""
import os
import re
import subprocess
from pathlib import Path

STABLE = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8", errors="replace").strip()


def version_at(sha, publishing):
    sha = git("rev-parse", "--verify", f"{sha}^{{commit}}")
    if publishing:
        for tag in git("tag", "--contains", sha).splitlines():
            if STABLE.fullmatch(tag):
                raise SystemExit(f"::error::El tag {tag} ya existe e incluye este commit. No se volverá a publicar.")
    tags = [t for t in git("tag", "--merged", sha).splitlines() if STABLE.fullmatch(t)]
    if not tags:
        return "0.1.0"
    patterns = [f"--match={tag}" for tag in tags]
    base = git("describe", "--tags", "--abbrev=0", *patterns, sha)
    major, minor, patch = map(int, base[1:].split("."))
    messages = git("log", "--format=%B%x00", f"{base}..{sha}").split("\0")
    subjects = [message.lstrip("\n").split("\n", 1)[0] for message in messages]
    if any("BREAKING CHANGE" in msg for msg in messages) or any("!:" in s for s in subjects):
        return f"{major + 1}.0.0"
    if any(re.match(r"^feat(?:\([^)]+\))?:", s) for s in subjects):
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


if __name__ == "__main__":
    version = version_at(os.environ["GITHUB_SHA"], os.environ["GITHUB_EVENT_NAME"] == "push")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"version={version}", "prerelease=false", sep="\n", file=output)
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as summary:
        print(f"## Versión calculada · v{version}", file=summary)
