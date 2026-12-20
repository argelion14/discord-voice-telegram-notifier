"""Run a disposable loopback-only panel with an offline release feed."""
import argparse
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
import uvicorn

from app.main import create_app
from app.version import parse_version


def preview():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current", default="1.4.2")
    parser.add_argument("--latest", default="1.5.0")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--port", type=int, default=8081)
    args = parser.parse_args()
    version = parse_version(args.latest)
    if not version:
        parser.error("--latest debe ser SemVer")

    def github(request):
        if args.offline:
            raise httpx.ConnectError("offline")
        if request.headers.get("If-None-Match") == '"preview"':
            return httpx.Response(304)
        entry = {"tag_name": f"v{version}", "prerelease": bool(version.prerelease)}
        payload = entry if request.url.path.endswith("/latest") else [entry]
        return httpx.Response(200, json=payload, headers={"ETag": '"preview"'})

    with TemporaryDirectory() as folder, patch.dict(os.environ, {
        "DATA_DIR": folder, "APP_VERSION": args.current, "APP_REPOSITORY": "",
        "APP_COMMIT": "0123456789abcdef", "APP_BUILD_DATE": "2026-01-01T12:00:00Z",
        "SMOKE_TEST": "", "SECRET_KEY": "", "UPDATE_CHECK_ENABLED": "true",
        "GITHUB_TOKEN": "", "COOKIE_SECURE": "", "ADMIN_USER": "", "ADMIN_PASSWORD": "",
        "DISCORD_TOKEN": "", "TELEGRAM_BOT_TOKEN": "", "TELEGRAM_CHAT_ID": "",
    }):
        app = create_app()
        app.state.update_transport = httpx.MockTransport(github)
        uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False, proxy_headers=False)


if __name__ == "__main__":
    preview()
