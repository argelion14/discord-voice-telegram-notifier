"""Fail closed if GitHub starts the protected job without a deployment review."""
import json
import sys


def approved(reviews):
    return any(
        review["state"].lower() == "approved"
        and any(env["name"] == "production" for env in review["environments"])
        for review in reviews
    )


if __name__ == "__main__" and not approved(json.load(sys.stdin)):
    raise SystemExit("::error::Falta la aprobación de production. Revisa Settings → Environments.")
