"""Apply the release policy to a local Trivy JSON report."""
import json
import os
import sys


def evaluate(report):
    results = report["Results"]
    if not any(result.get("Class") == "os-pkgs" for result in results):
        raise ValueError("Trivy no identificó los paquetes del sistema de la imagen")
    blocked, pending = [], []
    for result in results:
        for item in result.get("Vulnerabilities", []):
            severity = item["Severity"]
            if severity == "CRITICAL" or (severity == "HIGH" and item.get("FixedVersion")):
                blocked.append(item)
            elif severity == "HIGH":
                pending.append(item)
    return blocked, pending


if __name__ == "__main__":
    blocked, pending = evaluate(json.load(sys.stdin))
    for item in blocked + pending:
        print(item["Severity"], item["VulnerabilityID"], item["PkgName"],
              item["InstalledVersion"], "->", item.get("FixedVersion") or "sin corrección")
    summary = (f"Trivy · {sys.argv[1]} · {len(blocked)} bloqueantes · "
               f"{len(pending)} altas sin corrección")
    print(summary)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as output:
            print(summary, file=output)
    sys.exit(1 if blocked else 0)
