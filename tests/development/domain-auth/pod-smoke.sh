#!/usr/bin/env bash
# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Run with runagent -m <isolated-c0-module> bash -s.
set -euo pipefail

: "${CZERO_USER_DOMAIN:?Configure a domain on the isolated C0 module first}"
dex_image=ghcr.io/dexidp/dex:v2.46.1@sha256:ca5daa7da6be22465702e0d93ef74e064231460681093ac253e1479960c829b3
pg_image=$(podman inspect czero-postgres --format '{{.Image}}')
scratch=$(mktemp -d "$HOME/.c0-domain-auth.XXXXXXXX")
name=${scratch##*.}
pg_container="c0-auth-pg-$name"
pg_volume="c0-auth-data-$name"
dex_container="c0-auth-dex-$name"
remove_image=false
cleanup() {
    local failed=0
    podman rm --force --ignore --volumes "$dex_container" "$pg_container" >/dev/null || failed=1
    if podman volume exists "$pg_volume"; then
        podman volume rm "$pg_volume" >/dev/null || failed=1
    fi
    rm -f -- "$scratch/postgres.env" "$scratch/dex.json" || failed=1
    rmdir -- "$scratch" || failed=1
    if "$remove_image"; then
        podman image rm "$dex_image" >/dev/null || failed=1
    fi
    return "$failed"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
umask 077

read -r dex_port pg_port < <(podman exec -i czero python - <<'PY'
import socket
with socket.socket() as first, socket.socket() as second:
    for listener in (first, second):
        listener.bind(("127.0.0.1", 0))
    print(first.getsockname()[1], second.getsockname()[1])
PY
)

read -r ldap_port schema < <(python3 - "$scratch" "$dex_port" "$pg_port" <<'PY'
import json
import os
from pathlib import Path
import secrets
import sys
from agent.ldapproxy import Ldapproxy

scratch = Path(sys.argv[1])
dex_port, pg_port = map(int, sys.argv[2:])
domain = Ldapproxy().get_domain(os.environ["CZERO_USER_DOMAIN"])
if not domain or domain["host"] != "127.0.0.1" or domain["schema"] not in {"ad", "rfc2307"}:
    raise SystemExit("Expected an NS8 loopback directory proxy")
ad = domain["schema"] == "ad"
ldap_port = int(domain["port"])
password = secrets.token_hex(24)
(scratch / "postgres.env").write_text(
    f"POSTGRES_USER=dex\nPOSTGRES_DB=dex\nPOSTGRES_PASSWORD={password}\n")
origin = f"http://127.0.0.1:{dex_port}"
config = {
    "issuer": origin,
    "web": {"http": f"127.0.0.1:{dex_port}"},
    "storage": {"type": "postgres", "config": {
        "host": "127.0.0.1", "port": pg_port, "database": "dex", "user": "dex",
        "password": password, "ssl": {"mode": "disable"},
    }},
    "oauth2": {"pkce": {"enforce": True, "codeChallengeMethodsSupported": ["S256"]}},
    "staticClients": [{
        "id": "c0-fixture", "name": "C0 fixture", "secret": secrets.token_hex(24),
        "redirectURIs": [origin + "/unused-callback"],
    }],
    "connectors": [{"type": "ldap", "id": "ns8", "name": "NS8 directory", "config": {
        "host": f"10.0.2.2:{ldap_port}", "insecureNoSSL": True,
        "userSearch": {
            "baseDN": domain["base_dn"] if ad else "ou=People," + domain["base_dn"],
            "username": "sAMAccountName" if ad else "uid",
            "idAttr": "objectGUID" if ad else "entryUUID",
            "emailAttr": "mail", "nameAttr": "cn",
        },
    }}],
}
(scratch / "dex.json").write_text(json.dumps(config))
print(ldap_port, domain["schema"])
PY
)

# Check the existing proxy from inside the Podman network without submitting a bind.
podman exec czero python -c 'import socket, sys; socket.create_connection(("10.0.2.2", int(sys.argv[1])), 3).close()' "$ldap_port"

podman volume create "$pg_volume" >/dev/null
podman run --detach --pull=never --pod=czero-pod --name="$pg_container" --memory=256m \
    --cap-drop=ALL --security-opt=no-new-privileges \
    --volume="$pg_volume:/var/lib/postgresql/data:Z,U" --env-file="$scratch/postgres.env" \
    "$pg_image" postgres -c "port=$pg_port" -c listen_addresses=127.0.0.1 >/dev/null
for ((step=1; step<=40; step++)); do
    if ! podman container inspect "$pg_container" --format '{{.State.Running}}' | grep -qx true; then
        printf 'Disposable PostgreSQL container exited before readiness
' >&2
        exit 1
    fi
    if podman exec "$pg_container" pg_isready -q -h 127.0.0.1 -p "$pg_port" -U dex -d dex 2>/dev/null; then
        break
    fi
    sleep 1
done
podman exec "$pg_container" pg_isready -q -h 127.0.0.1 -p "$pg_port" -U dex -d dex

if ! podman image exists "$dex_image"; then
    podman pull "$dex_image" >/dev/null
    remove_image=true
fi
podman run --detach --pull=never --pod=czero-pod --name="$dex_container" --memory=128m \
    --user=0:0 --cap-drop=ALL --security-opt=no-new-privileges -e DEX_SESSIONS_ENABLED=true \
    --volume="$scratch/dex.json:/fixture/dex.json:ro,Z" "$dex_image" dex serve /fixture/dex.json >/dev/null

podman exec -i czero python - "$dex_port" "$schema" <<'PY'
import json
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

origin = f"http://127.0.0.1:{int(sys.argv[1])}"
for _ in range(30):
    try:
        with urlopen(origin + "/.well-known/openid-configuration", timeout=2) as response:
            metadata = json.load(response)
        break
    except (OSError, URLError):
        time.sleep(1)
else:
    raise SystemExit("Dex discovery unavailable")
if metadata["issuer"] != origin or "S256" not in metadata["code_challenge_methods_supported"]:
    raise SystemExit("Unexpected Dex configuration")
print(json.dumps({"directory_schema": sys.argv[2], "ldapproxy_reachable": True,
                  "discovery": True, "s256": True,
                  "introspection": "introspection_endpoint" in metadata,
                  "logout": "end_session_endpoint" in metadata,
                  "revocation": "revocation_endpoint" in metadata}))
PY
tables=$(podman exec "$pg_container" psql -p "$pg_port" -U dex -d dex -Atc \
    "select count(*) from pg_tables where schemaname = 'public'")
test "$tables" -gt 0
printf 'Dex tables in disposable PostgreSQL: %s\n' "$tables"
