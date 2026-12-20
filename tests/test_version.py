import json
import runpy
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

version_at = runpy.run_path(str(Path(__file__).parents[1] / ".github/scripts/version.py"))["version_at"]
check_release = runpy.run_path(str(Path(__file__).parents[1] / ".github/scripts/check-release.py"))["check_release"]


def test_partial_rerun_checks_current_releases():
    def published(tag):
        return {"tag_name": tag, "draft": False, "prerelease": False}

    pages = [[published("v1.9.9"), dict(published("v3.0.0"), draft=True),
              dict(published("v2.0.0"), prerelease=True), published("nightly")]]
    with patch("subprocess.check_output") as api:
        api.return_value = json.dumps(pages)
        check_release("owner/repo", "1.10.0")
        pages.append([published("v1.10.1")])
        api.return_value = json.dumps(pages)
        for version in ("1.10.0", "1.10.1"):
            with pytest.raises(SystemExit, match="v1.10.1"):
                check_release("owner/repo", version)
        api.side_effect = subprocess.CalledProcessError(1, "gh")
        with pytest.raises(subprocess.CalledProcessError):
            check_release("owner/repo", "4.0.0")


def test_semver(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def git(*args):
        subprocess.run(["git", "-c", "user.name=CI", "-c", "user.email=ci@example.com",
                        "-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false", *args], check=True)

    def commit(message):
        git("commit", "--allow-empty", "-m", message)

    git("init", "-q")
    commit("feat: primera versión")
    assert version_at("HEAD", True) == "0.1.0"
    git("tag", "v1.2.3")
    with pytest.raises(SystemExit, match="ya existe"):
        version_at("HEAD", True)
    assert version_at("HEAD", False) == "1.2.4"
    commit("fix: cambio")
    git("tag", "v1.2.4-rc1")
    assert version_at("HEAD", True) == "1.2.4"
    commit("feat: panel")
    commit("docs: cambios")
    assert version_at("HEAD", True) == "1.3.0"
    commit("fix(api)!: cambio")
    assert version_at("HEAD", True) == "2.0.0"
    git("tag", "v2.0.0")
    with pytest.raises(SystemExit, match="ya existe"):
        version_at("HEAD~1", True)
    commit("feat: panel nuevo\n\nBREAKING CHANGE: retira la interfaz anterior")
    assert version_at("HEAD", True) == "3.0.0"
