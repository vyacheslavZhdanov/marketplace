#!/usr/bin/env python3
import json
import os
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit


def main():
    try:
        config_path = (Path.home() / ".config" / "my-tools" / "forgejo.json").resolve()
        with config_path.open(encoding="utf-8") as config_file:
            config = json.load(config_file)
    except (OSError, ValueError, RuntimeError):
        raise ValueError("Cannot read Forgejo configuration") from None

    if not isinstance(config, dict):
        raise ValueError("Forgejo configuration must be an object")
    url = config.get("url")
    token = config.get("token")
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Forgejo URL must be an HTTPS URL")
    try:
        parsed_url = urlsplit(url)
        valid_url = (
            parsed_url.scheme == "https"
            and parsed_url.hostname
            and not parsed_url.username
            and not parsed_url.password
        )
        parsed_url.port
    except ValueError:
        valid_url = False
    if not valid_url or url != url.strip() or any(char.isspace() for char in url):
        raise ValueError("Forgejo URL must be an HTTPS URL without credentials")
    if not isinstance(token, str) or not token.strip():
        raise ValueError("Forgejo token is missing")

    ca_value = config.get("ca_file")
    if ca_value is not None and (not isinstance(ca_value, str) or not ca_value):
        raise ValueError("Forgejo CA path is invalid")
    ca_path = Path(ca_value) if ca_value else config_path.parent / "gri-ca.pem"
    if not ca_path.is_absolute():
        ca_path = config_path.parent.parent / ca_path
    try:
        ca_path = ca_path.resolve()
        if not ca_path.is_file() or not os.access(ca_path, os.R_OK):
            raise ValueError("Forgejo CA file is missing or unreadable")
    except (OSError, RuntimeError):
        raise ValueError("Forgejo CA file is missing or unreadable") from None

    env = {
        key: value
        for key, value in os.environ.items()
        if key.lower() not in {"http_proxy", "https_proxy", "all_proxy"}
    }
    env.update(
        FORGEJO_URL=url,
        FORGEJO_ACCESS_TOKEN=token.strip(),
        FORGEJO_TLS_CA=str(ca_path),
    )
    executable = next(
        (
            found
            for path in os.get_exec_path(env)
            if os.path.isabs(path)
            for found in [shutil.which(os.path.join(path, "forgejo-mcp"))]
            if found
        ),
        None,
    )
    if executable is None:
        raise ValueError("Cannot find forgejo-mcp in absolute PATH directories")
    try:
        os.execve(executable, [executable, "--transport", "stdio"], env)
    except (OSError, ValueError):
        raise ValueError("Cannot start forgejo-mcp from PATH") from None


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        print(f"forgejo-mcp launcher: {error}", file=sys.stderr)
        sys.exit(1)
