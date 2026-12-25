"""Compute the next stable release from the checked-out history."""
import html
import os
import re
import subprocess
from pathlib import Path

STABLE = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8", errors="replace").strip()


def release_plan(sha, publishing):
    sha = git("rev-parse", "--verify", f"{sha}^{{commit}}")
    if publishing:
        for tag in git("tag", "--contains", sha).splitlines():
            if STABLE.fullmatch(tag):
                raise SystemExit(f"::error::El tag {tag} ya existe e incluye este commit. No se volverá a publicar.")
    tags = [t for t in git("tag", "--merged", sha).splitlines() if STABLE.fullmatch(t)]
    if not tags:
        return None, "0.1.0", "Inicial"
    patterns = [f"--match={tag}" for tag in tags]
    base = git("describe", "--tags", "--abbrev=0", *patterns, sha)
    major, minor, patch = map(int, base[1:].split("."))
    messages = git("log", "--format=%B%x00", f"{base}..{sha}").split("\0")
    subjects = [message.lstrip("\n").split("\n", 1)[0] for message in messages]
    if any("BREAKING CHANGE" in msg for msg in messages) or any("!:" in s for s in subjects):
        return base, f"{major + 1}.0.0", "MAJOR"
    if any(re.match(r"^feat(?:\([^)]+\))?:", s) for s in subjects):
        return base, f"{major}.{minor + 1}.0", "MINOR"
    return base, f"{major}.{minor}.{patch + 1}", "PATCH"


def version_at(sha, publishing):
    return release_plan(sha, publishing)[1]


def review_summary(sha, base, version, bump):
    repo = os.environ["GITHUB_SERVER_URL"] + "/" + os.environ["GITHUB_REPOSITORY"]
    commits = f"{base}..{sha}" if base else sha
    change_url = f"{repo}/compare/{base}...{sha}" if base else f"{repo}/commits/{sha}"
    subjects = git("log", "-n", "25", "--format=%h %s", commits)
    # Treat commit subjects as plain text, never as Markdown instructions or links.
    lines = "\n".join(html.escape(line[:180]) for line in subjects.splitlines())
    return (
        f"## {base or 'Sin versión previa'} → v{version} · {bump}\n\n"
        f"Rama <code>{html.escape(os.environ['GITHUB_REF_NAME'])}</code> · "
        f"[{sha[:12]}]({repo}/commit/{sha})\n\n"
        f"[Todos los cambios]({change_url}) · hasta 25 commits recientes\n\n"
        f"<pre>{lines or 'Sin cambios desde el tag'}</pre>"
    )


if __name__ == "__main__":
    sha = os.environ["GITHUB_SHA"]
    base, version, bump = release_plan(sha, os.environ["GITHUB_EVENT_NAME"] == "push")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"version={version}", "prerelease=false", sep="\n", file=output)
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as summary:
        print(review_summary(sha, base, version, bump), file=summary)
