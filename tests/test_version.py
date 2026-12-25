import json
import runpy
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

github = Path(__file__).parents[1] / ".github"
version_script = runpy.run_path(str(github / "scripts/version.py"))
version_at = version_script["version_at"]
approved = runpy.run_path(str(github / "scripts/check-approval.py"))["approved"]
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


def test_approval_history():
    review = {"state": "approved", "environments": [{"name": "production"}]}
    assert approved([review])
    assert not approved([])
    assert not approved([dict(review, state="rejected")])
    assert not approved([dict(review, environments=[{"name": "github-pages"}])])


def test_release_gate():
    workflow = yaml.load((github / "workflows/release.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    jobs = workflow["jobs"]
    assert workflow["on"]["push"]["branches"] == ["main"]
    assert "workflow_dispatch" in workflow["on"]
    assert jobs["build"]["needs"] == "version"
    assert "if" not in jobs["build"]
    gate = jobs["approval"]
    assert gate["environment"] == "production"
    assert set(gate["needs"]) == {"version", "build"}
    assert gate["if"] == "github.event_name == 'push' && github.ref == 'refs/heads/main'"
    assert any("check-approval.py" in step.get("run", "") for step in gate["steps"])
    writers = {name for name, job in jobs.items() if "write" in job.get("permissions", {}).values()}
    assert writers == {"draft", "image", "release"}
    for name in writers:
        assert "approval" in jobs[name]["needs"]
        assert jobs[name]["if"] == "github.event_name == 'push' && needs.approval.result == 'success'"
    assert "draft" in jobs["image"]["needs"]
    assert "image" in jobs["release"]["needs"]
    retention = {step["with"]["name"]: int(step["with"]["retention-days"])
                 for step in jobs["build"]["steps"] if "upload-artifact@" in step.get("uses", "")}
    assert retention.keys() == {"tested-oci", "sbom"}
    assert min(retention.values()) >= 31


def test_review_summary(monkeypatch):
    monkeypatch.setenv("GITHUB_SERVER_URL", "https://github.com")
    monkeypatch.setenv("GITHUB_REPOSITORY", "owner/repo")
    monkeypatch.setenv("GITHUB_REF_NAME", "main")
    with patch("subprocess.check_output", return_value="abc feat: </pre><img>"):
        summary = version_script["review_summary"]("abc", "v1.0.0", "1.1.0", "MINOR")
        initial = version_script["review_summary"]("abc", None, "0.1.0", "Inicial")
    assert "v1.0.0 → v1.1.0 · MINOR" in summary
    assert "/compare/v1.0.0...abc" in summary
    assert "&lt;img&gt;" in summary and "<img>" not in summary
    assert "Sin versión previa" in initial and "/commits/abc" in initial
