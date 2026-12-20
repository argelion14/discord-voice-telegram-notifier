"""Recheck published releases at the point of mutation, including partial reruns."""
import json
import os
import re
import subprocess


def check_release(repo, version):
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"repos/{repo}/releases?per_page=100",
    ]))
    candidate = tuple(map(int, version.split(".")))
    for page in pages:
        for release in page:
            tag = release["tag_name"]
            if release["draft"] or release["prerelease"] or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
                continue
            if tuple(map(int, tag[1:].split("."))) >= candidate:
                raise SystemExit(f"::error::Ya se publicó {tag}. Se bloquea la publicación de v{version}.")


if __name__ == "__main__":
    check_release(os.environ["GH_REPO"], os.environ["VERSION"])
