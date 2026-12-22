import runpy
from pathlib import Path

import pytest

evaluate = runpy.run_path(Path(__file__).resolve().parents[1] / ".github/scripts/image-policy.py")["evaluate"]


def test_image_policy_covers_os_and_python_packages():
    critical = {"Severity": "CRITICAL"}
    fixed = {"Severity": "HIGH", "FixedVersion": "1.2.3"}
    pending = {"Severity": "HIGH", "FixedVersion": ""}
    report = {"Results": [
        {"Class": "os-pkgs", "Vulnerabilities": [critical, pending]},
        {"Class": "lang-pkgs", "Vulnerabilities": [fixed, {"Severity": "MEDIUM"}]},
    ]}
    assert evaluate(report) == ([critical, fixed], [pending])


def test_image_policy_accepts_clean_image():
    assert evaluate({"Results": [{"Class": "os-pkgs"}]}) == ([], [])


@pytest.mark.parametrize("results", [[], [{"Class": "lang-pkgs"}]])
def test_image_policy_rejects_missing_os_scan(results):
    with pytest.raises(ValueError):
        evaluate({"Results": results})
