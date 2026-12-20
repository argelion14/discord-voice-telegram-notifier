import runpy
import subprocess
from pathlib import Path

import pytest

version_at = runpy.run_path(str(Path(__file__).parents[1] / ".github/scripts/version.py"))["version_at"]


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
