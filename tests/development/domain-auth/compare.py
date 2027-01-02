#!/usr/bin/env python3
# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare disposable LDAP and provider fixtures without configuring a C0 installation."""

import argparse
import base64
from contextlib import ExitStack
from hashlib import sha256
from html.parser import HTMLParser
from http.cookiejar import CookieJar, DefaultCookiePolicy
import json
import math
import resource
from pathlib import Path
import secrets
import signal
import socket
import statistics
import subprocess
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener
from uuid import UUID


IMAGES = {
    "ldap": "alpine:3.25.0@sha256:69447917796609cfd4bc55d0e4989e311549510ca3c5ee4eb768e25dce5f78bc",
    "postgres": "pgvector/pgvector:0.8.7-pg17-bookworm@sha256:7d0a41464797aeb9862dfdc0bbf1526b82cfd324cdd8036df19e3545f4a9ccb8",
    "dex": "ghcr.io/dexidp/dex:v2.46.1@sha256:ca5daa7da6be22465702e0d93ef74e064231460681093ac253e1479960c829b3",
    "keycloak": "ghcr.io/nethserver/idp-keycloak@sha256:175bddd31f8ed3fa47a92a85e607655d0e752db5dee19ff04c3011d1baf3826d",
}
LDAP_PACKAGES = ("openldap=2.6.15-r0", "openldap-back-mdb=2.6.15-r0", "openldap-overlay-ppolicy=2.6.15-r0")
SAMBA_PACKAGES = ("samba-dc=4.23.14-r0", "samba-common-tools=4.23.14-r0")
BASE = "dc=c0-fixture,dc=test"
ADMIN = f"cn=admin,{BASE}"
PEOPLE = f"ou=People,{BASE}"
USER = f"uid=reader,{PEOPLE}"
CLIENT = "c0-fixture"
LOCKED = "(!(pwdAccountLockedTime=*))"
SCOPE = "openid profile offline_access"


def run(*args, data=None, check=True):
    return subprocess.run(args, input=data, capture_output=True, text=True, timeout=120, check=check)


def docker(*args, **kwargs):
    return run("docker", *args, **kwargs)


def eventually(probe):
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        try:
            if value := probe():
                return value
        except (URLError, OSError):
            pass
        time.sleep(0.5)
    raise RuntimeError("fixture did not become ready")


def loopback_origin():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return f"http://127.0.0.1:{sock.getsockname()[1]}"


class Lab:
    def __init__(self, stack, directory, schema):
        self.stack = stack
        self.directory = Path(directory)
        self.network = "c0-domain-auth-" + secrets.token_hex(6)
        self.names = {}
        self.ad = schema == "ad"
        self.users_dn = BASE if self.ad else PEOPLE
        self.login_attr = "sAMAccountName" if self.ad else "uid"
        self.uuid_attr = "objectGUID" if self.ad else "entryUUID"
        self.user_filter = "(objectCategory=person)" if self.ad else "(objectClass=inetOrgPerson)"
        self.enabled_filter = "(!(userAccountControl:1.2.840.113556.1.4.803:=2))" if self.ad else LOCKED
        self.bind_dn = "Administrator@c0-fixture.test" if self.ad else ADMIN
        self.reader_dn = f"CN=reader,CN=Users,{BASE}" if self.ad else USER
        self.password = "Fixture1!" + secrets.token_hex(20)
        self.admin_password = "Fixture1!" + secrets.token_hex(20)
        self.db_password = secrets.token_hex(20)
        self.client_secret = secrets.token_hex(24)
        self.callback = loopback_origin() + "/callback"
        docker("network", "create", self.network)
        self.stack.callback(docker, "network", "rm", self.network)

    def file(self, name, content):
        path = self.directory / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def start(self, service, *options, command=()):
        name = f"{self.network}-{service}"
        docker("create", "--pull=never", "--network", self.network, "--network-alias", service,
               "--name", name, *options, IMAGES[service], *command)
        self.stack.callback(docker, "rm", "--force", "--volumes", name)
        self.names[service] = name
        docker("start", name)

    def start_directory(self):
        if self.ad:
            self.start_ad()
        else:
            self.start_ldap()
        admin_file = self.file("ldap-admin", self.admin_password)
        user_file = self.file("ldap-user", self.password)
        port = docker("port", self.names["ldap"], "389/tcp").stdout.strip().rsplit(":", 1)[1]
        url = f"ldap://127.0.0.1:{port}"
        self.ldap_admin = ("-x", "-H", url, "-D", self.bind_dn, "-y", admin_file)
        self.ldap_bind = ("-x", "-H", url, "-D", self.reader_dn, "-y", user_file)
        result = eventually(lambda: self.directory_entry())
        self.ldap_uuid = str(UUID(bytes_le=base64.b64decode(result))) if self.ad else str(UUID(result))

    def start_ad(self):
        script = self.file("samba.sh", f"""\
set -eu
apk add -q {' '.join(SAMBA_PACKAGES)}
rm /etc/samba/smb.conf
samba-tool domain provision --server-role=dc --realm=C0-FIXTURE.TEST --domain=C0FIXTURE \
  --adminpass="$FIXTURE_ADMIN" --dns-backend=SAMBA_INTERNAL --option=posix:eadb=/var/lib/samba/eadb.tdb
sed -i '/^[[]global[]]/a\\ldap server require strong auth = no' /etc/samba/smb.conf
samba-tool user create reader "$FIXTURE_PASSWORD" --mail-address=reader@c0-fixture.test
exec samba --foreground --no-process-group
""")
        self.start("ldap", "-h", "fixture-dc", "-p", "127.0.0.1::389",
                   "-e", f"FIXTURE_ADMIN={self.admin_password}", "-e", f"FIXTURE_PASSWORD={self.password}",
                   "-v", f"{script}:/fixture/samba.sh:ro", command=("sh", "/fixture/samba.sh"))

    def start_ldap(self):
        config = self.file("slapd.conf", f"""include /etc/openldap/schema/core.schema
include /etc/openldap/schema/cosine.schema
include /etc/openldap/schema/nis.schema
include /etc/openldap/schema/inetorgperson.schema
modulepath /usr/lib/openldap
moduleload back_mdb
moduleload ppolicy
pidfile /run/slapd.pid
database mdb
maxsize 10485760
directory /var/lib/openldap/openldap-data
suffix {BASE}
rootdn {ADMIN}
rootpw {self.admin_password}
access to attrs=userPassword by anonymous auth by * none
access to * by * none
overlay ppolicy
ppolicy_default cn=policy,{BASE}
""")
        entries = self.file("users.ldif", f"""dn: {BASE}
objectClass: dcObject
objectClass: organization
o: C0 fixture
dc: c0-fixture

dn: cn=policy,{BASE}
objectClass: person
objectClass: pwdPolicy
cn: policy
sn: Policy
pwdAttribute: userPassword
pwdLockout: TRUE

dn: {PEOPLE}
objectClass: organizationalUnit
ou: People

dn: {USER}
objectClass: inetOrgPerson
objectClass: posixAccount
uid: reader
cn: Fixture Reader
sn: Reader
mail: reader@c0-fixture.test
uidNumber: 10000
gidNumber: 10000
homeDirectory: /nonexistent
userPassword: {self.password}
""")
        self.start("ldap", "-p", "127.0.0.1::389",
                   "-v", f"{config}:/fixture/slapd.conf:ro", "-v", f"{entries}:/fixture/users.ldif:ro",
                   command=("sh", "-ec", "apk add -q " + " ".join(LDAP_PACKAGES)
                            + "; mkdir -p /var/lib/openldap/openldap-data"
                            + "; slapadd -f /fixture/slapd.conf -l /fixture/users.ldif"
                            + "; exec slapd -d 0 -f /fixture/slapd.conf -h ldap://0.0.0.0:389"))

    def directory_entry(self, *, enabled=False):
        user = f"({self.login_attr}=reader)"
        selector = f"(&{user}{self.enabled_filter})" if enabled else user
        result = run("ldapsearch", "-LLL", "-o", "nettimeout=2", "-o", "ldif-wrap=no", *self.ldap_admin,
                     "-b", self.users_dn, selector, self.uuid_attr, check=False)
        if result.returncode:
            return None
        values = [line.partition(":")[2].lstrip(": ") for line in result.stdout.splitlines()
                  if line.startswith(self.uuid_attr + ":")]
        return values[0] if len(values) == 1 else None

    def direct_login(self, password_file=None):
        if not self.directory_entry(enabled=True):
            return False
        bind = self.ldap_bind if password_file is None else (*self.ldap_bind[:-1], password_file)
        return run("ldapwhoami", *bind, check=False).returncode == 0

    def rename_entry(self, *, restore=False):
        original, parent = self.reader_dn.split(",", 1)
        renamed = "cn=RenamedFixture"
        current, target = (renamed, original) if restore else (original, renamed)
        # OpenLDAP uses uid in the original DN. AD uses a separate login attribute.
        run("ldapmodify", *self.ldap_admin, data=f"""\
dn: {current},{parent}
changetype: modrdn
newrdn: {target}
deleteoldrdn: {int(self.ad or restore)}
""")

    def lock_account(self):
        if self.ad:
            docker("exec", self.names["ldap"], "samba-tool", "user", "disable", "reader")
            return
        run("ldapmodify", *self.ldap_admin, data=f"""dn: {USER}
changetype: modify
add: pwdAccountLockedTime
pwdAccountLockedTime: 000001010000Z
""")

    def start_database(self):
        self.start("postgres", "-e", "POSTGRES_USER=fixture",
                   "-e", f"POSTGRES_PASSWORD={self.db_password}", "-e", "POSTGRES_DB=postgres",
                   "--tmpfs", "/var/lib/postgresql/data:rw,size=256m")
        eventually(lambda: docker("exec", self.names["postgres"],
                                  "pg_isready", "-h", "127.0.0.1", "-U", "fixture", "-d", "postgres", check=False).returncode == 0)
        for service in ("dex", "keycloak"):
            docker("exec", self.names["postgres"], "createdb", "-U", "fixture", service)

    def start_dex(self, origin):
        config = {
            "issuer": origin, "web": {"http": "0.0.0.0:8080"},
            "storage": {"type": "postgres", "config": {
                "host": "postgres", "port": 5432, "database": "dex", "user": "fixture",
                "password": self.db_password, "ssl": {"mode": "disable"},
            }},
            "oauth2": {"skipApprovalScreen": True, "pkce": {
                "enforce": True, "codeChallengeMethodsSupported": ["S256"],
            }},
            "staticClients": [{
                "id": CLIENT, "name": "C0 fixture", "secret": self.client_secret,
                "redirectURIs": [self.callback], "postLogoutRedirectURIs": [self.callback],
            }],
            "connectors": [{"type": "ldap", "id": "fixture", "name": "Fixture LDAP", "config": {
                "host": "ldap:389", "insecureNoSSL": True, "bindDN": self.bind_dn, "bindPW": self.admin_password,
                "userSearch": {"baseDN": self.users_dn, "filter": f"(&{self.user_filter}{self.enabled_filter})",
                               "username": self.login_attr, "idAttr": self.uuid_attr, "emailAttr": "mail",
                               "nameAttr": "cn", "preferredUsernameAttr": self.login_attr},
            }}],
        }
        path = self.file("dex.json", json.dumps(config))
        self.start("dex", "-e", "DEX_SESSIONS_ENABLED=true",
                   "-p", f"127.0.0.1:{urlsplit(origin).port}:8080",
                   "-v", f"{path}:/fixture/dex.json:ro", command=("dex", "serve", "/fixture/dex.json"))

    def start_keycloak(self, origin):
        mapper = {
            "name": "ldap_uuid", "protocol": "openid-connect", "protocolMapper": "oidc-usermodel-attribute-mapper",
            "config": {"user.attribute": "LDAP_ID", "claim.name": "ldap_uuid", "jsonType.label": "String",
                       "id.token.claim": "true", "access.token.claim": "true"},
        }
        audience_mapper = {
            "name": "client audience", "protocol": "openid-connect", "protocolMapper": "oidc-audience-mapper",
            "config": {"included.client.audience": CLIENT, "access.token.claim": "true",
                       "introspection.token.claim": "true", "id.token.claim": "false"},
        }
        if self.ad:
            mapper["protocolMapper"] = "script-ldap-id-upper.js"
            mapper["config"].pop("user.attribute")
        ldap_options = {
            "enabled": "true", "editMode": "READ_ONLY", "connectionUrl": "ldap://ldap:389",
            "authType": "simple", "bindDn": self.bind_dn, "bindCredential": self.admin_password,
            "importEnabled": "true", "syncRegistrations": "false", "trustEmail": "true",
            "useTruststoreSpi": "never", "vendor": "ad" if self.ad else "other", "usersDn": self.users_dn,
            "searchScope": "2" if self.ad else "1", "usernameLDAPAttribute": self.login_attr,
            "rdnLDAPAttribute": "cn" if self.ad else "uid", "uuidLDAPAttribute": self.uuid_attr,
            "userObjectClasses": "person, organizationalPerson, user" if self.ad else "inetOrgPerson, posixAccount",
        }
        ldap_mappers = [{
            "name": name, "providerId": "user-attribute-ldap-mapper",
            "config": {"user.model.attribute": [name], "ldap.attribute": [attribute],
                       "read.only": ["true"], "always.read.value.from.ldap": ["true"]},
        } for name, attribute in (("username", self.login_attr), ("email", "mail"),
                                   ("firstName", "givenName"), ("lastName", "sn"))]
        realm = {
            "realm": "fixture", "enabled": True, "sslRequired": "none",
            "clients": [{
                "clientId": CLIENT, "secret": self.client_secret, "enabled": True, "publicClient": False,
                "standardFlowEnabled": True, "redirectUris": [self.callback],
                "attributes": {"pkce.code.challenge.method": "S256",
                               "post.logout.redirect.uris": self.callback}, "protocolMappers": [mapper, audience_mapper],
            }],
            "components": {"org.keycloak.storage.UserStorageProvider": [{
                "name": "fixture LDAP", "providerId": "ldap",
                "config": {name: [value] for name, value in ldap_options.items()},
                "subComponents": {"org.keycloak.storage.ldap.mappers.LDAPStorageMapper": ldap_mappers},
            }]},
        }
        path = self.file("fixture-realm.json", json.dumps(realm))
        self.start("keycloak", "-p", f"127.0.0.1:{urlsplit(origin).port}:8080",
                   "-v", f"{path}:/opt/keycloak/data/import/fixture-realm.json:ro",
                   "-e", "KC_DB=postgres", "-e", "KC_DB_URL=jdbc:postgresql://postgres/keycloak",
                   "-e", "KC_DB_USERNAME=fixture", "-e", f"KC_DB_PASSWORD={self.db_password}",
                   "-e", "JAVA_OPTS_APPEND=-XX:ActiveProcessorCount=2",
                   command=("start", "--optimized", "--http-enabled=true", "--hostname", origin, "--import-realm"))

    def resources(self, service):
        name = self.names[service]
        image_bytes = int(docker("image", "inspect", "--format", "{{.Size}}", IMAGES[service]).stdout)
        writable_bytes = int(docker("inspect", "--size", "--format", "{{.SizeRw}}", name).stdout)
        stats = docker("stats", "--no-stream", "--format", "{{.CPUPerc}} {{.MemUsage}}", name).stdout.split()
        database_bytes = int(docker("exec", self.names["postgres"], "psql", "-U", "fixture", "-d", service,
                                    "-Atc", "select pg_database_size(current_database())").stdout)
        return {"image_bytes": image_bytes, "writable_bytes": writable_bytes,
                "database_bytes": database_bytes, "cpu_snapshot": stats[0], "memory": " ".join(stats[1:])}


class LoginForm(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.forms = []
        self.current = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "form":
            self.current = (attributes.get("action", ""), {})
            self.forms.append(self.current)
        if tag == "input" and self.current and attributes.get("type") == "hidden" and "name" in attributes:
            self.current[1][attributes["name"]] = attributes.get("value", "")

    def handle_endtag(self, tag):
        if tag == "form":
            self.current = None


class IsolatedRedirects(HTTPRedirectHandler):
    def __init__(self, origin, callback):
        self.origin = urlsplit(origin).netloc
        self.callback = callback

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if newurl.split("?", 1)[0] == self.callback or urlsplit(newurl).netloc != self.origin:
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(opener, url, fields=None, secret=None):
    data = urlencode(fields).encode() if fields is not None else None
    headers = {}
    if secret:
        headers["Authorization"] = "Basic " + base64.b64encode(f"{CLIENT}:{secret}".encode()).decode()
    try:
        response = opener.open(Request(url, data=data, headers=headers), timeout=30)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.headers.get("Location", ""), response.read().decode(), response.geturl()


def claims(token):
    payload = token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))


def b64(value):
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


class Provider:
    def __init__(self, lab, service, origin, issuer):
        self.lab = lab
        self.origin = origin
        self.opener = build_opener(IsolatedRedirects(origin, lab.callback))
        self.metadata = eventually(lambda: self.get_metadata(issuer))
        self.scope = SCOPE + (" federated:id" if service == "dex" else "")

    def get_metadata(self, issuer):
        status, _, body, _ = request(self.opener, issuer + "/.well-known/openid-configuration")
        if status != 200:
            return None
        metadata = json.loads(body)
        if metadata["issuer"] != issuer or any(
                urlsplit(value).netloc != urlsplit(self.origin).netloc
                for key, value in metadata.items() if key.endswith("_endpoint") or key == "jwks_uri"):
            raise RuntimeError("unexpected provider metadata")
        return metadata

    def post(self, endpoint, fields):
        status, _, body, _ = request(self.opener, self.metadata[endpoint], fields, self.lab.client_secret)
        return status, json.loads(body) if body.startswith("{") else {}

    def login(self, *, reauthenticate=False, with_pkce=True, offline=True):
        browser = build_opener(IsolatedRedirects(self.origin, self.lab.callback), HTTPCookieProcessor(CookieJar(
            DefaultCookiePolicy(secure_protocols=("http", "https")))))
        verifier = secrets.token_urlsafe(48)
        nonce, state = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
        data = {"client_id": CLIENT, "redirect_uri": self.lab.callback, "response_type": "code",
                "scope": self.scope if offline else "openid profile", "nonce": nonce, "state": state,
                "prompt": "login" if reauthenticate else "consent"}
        if with_pkce:
            data.update(code_challenge_method="S256", code_challenge=b64(sha256(verifier.encode()).digest()))
        url = self.metadata["authorization_endpoint"] + "?" + urlencode(data)
        status, location, body, page_url = request(browser, url)
        if status == 200 and (forms := LoginForm(body).forms):
            action, hidden = forms[0]
            status, location, body, page_url = self.submit(browser, page_url, action, {
                **hidden, "login": "reader", "username": "reader", "password": self.lab.password,
            })
        if status == 200:
            for action, hidden in LoginForm(body).forms:
                if hidden.get("approval") == "approve":
                    status, location, _, _ = self.submit(browser, page_url, action, hidden)
                    break
        result = parse_qs(urlsplit(location).query)
        if status not in (302, 303) or not location.startswith(self.lab.callback + "?") or "code" not in result:
            return None
        if result.get("state") != [state]:
            raise RuntimeError("provider callback had unexpected state")
        status, tokens = self.post("token_endpoint", {
            "grant_type": "authorization_code", "redirect_uri": self.lab.callback,
            "code": result["code"][0], "code_verifier": verifier,
        })
        if status != 200 or claims(tokens["id_token"]).get("nonce") != nonce:
            raise RuntimeError("token response or nonce rejected")
        return browser, tokens

    def submit(self, browser, page_url, action, fields):
        target = urljoin(page_url, action)
        if urlsplit(target).netloc != urlsplit(self.origin).netloc:
            raise RuntimeError("unexpected login form origin")
        return request(browser, target, fields)

    def active(self, token):
        if "introspection_endpoint" not in self.metadata:
            return None
        status, value = self.post("introspection_endpoint", {"token": token, "token_type_hint": "access_token"})
        return status == 200 and value.get("active") is True

    def refresh(self, tokens):
        return self.post("token_endpoint", {"grant_type": "refresh_token", "refresh_token": tokens["refresh_token"]})

    def revoke(self, tokens):
        if "revocation_endpoint" not in self.metadata:
            return None
        status, _ = self.post("revocation_endpoint", {"token": tokens["refresh_token"], "token_type_hint": "refresh_token"})
        return status == 200 and self.refresh(tokens)[0] in (400, 401)


def measure(operation, samples):
    if not operation():
        raise RuntimeError("warm-up login failed")
    durations = []
    for _ in range(samples):
        started = time.monotonic()
        if not operation():
            raise RuntimeError("measured login failed")
        durations.append((time.monotonic() - started) * 1000)
    return {"samples": samples, "median_ms": round(statistics.median(durations), 1),
            "p95_ms": round(sorted(durations)[math.ceil(samples * 0.95) - 1], 1)}


def provider_results(provider, expected_uuid, samples):
    if provider.login(with_pkce=False):
        raise RuntimeError("provider accepted a login without PKCE")
    if provider.login(reauthenticate=True) is None:
        return {"login": False, "pkce_required": None}, None
    durations = measure(provider.login, samples)
    _, interactive_tokens = provider.login(offline=False)
    _, tokens = provider.login()
    identity = claims(tokens["id_token"])
    access = claims(tokens["access_token"])
    refreshed_status, refreshed = provider.refresh(tokens)
    revocation = provider.revoke(refreshed) if refreshed_status == 200 else None
    logout_active = None
    logout_active_before = None
    logout_refresh = None
    if "end_session_endpoint" in provider.metadata:
        browser, logout_tokens = provider.login()
        logout_active_before = provider.active(logout_tokens["access_token"])
        logout_url = provider.metadata["end_session_endpoint"] + "?" + urlencode({
            "client_id": CLIENT, "id_token_hint": logout_tokens["id_token"],
            "post_logout_redirect_uri": provider.lab.callback,
        })
        logout_status, location, _, _ = request(browser, logout_url)
        logout_active = provider.active(logout_tokens["access_token"])
        logout_refresh = provider.refresh(logout_tokens)[0] == 200
        logout_redirect = logout_status in (302, 303) and location == provider.lab.callback
    else:
        logout_redirect = None
    _, lock_tokens = provider.login()
    return {
        "login": True, "timing": durations, "pkce_required": True,
        "interactive_refresh_issued": "refresh_token" in interactive_tokens,
        "ldap_uuid_claim_matches": str(identity.get("ldap_uuid", "")).lower() == expected_uuid,
        "federated_id_uuid_matches": identity.get("federated_claims", {}).get("user_id") == expected_uuid,
        "access_payload_typ_bearer": access.get("typ") == "Bearer",
        "access_token_active": provider.active(lock_tokens["access_token"]),
        "offline_scope_returned": "offline_access" in tokens.get("scope", "").split(),
        "refresh_works": refreshed_status == 200,
        "refresh_returns_offline_scope": "offline_access" in refreshed.get("scope", "").split(),
        "refresh_revoked": revocation, "logout_callback": logout_redirect,
        "access_active_before_logout": logout_active_before, "access_active_after_logout": logout_active,
        "offline_refresh_works_after_logout": logout_refresh,
    }, lock_tokens


def compare(lab, samples):
    lab.start_directory()
    lab.start_database()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    timing = measure(lab.direct_login, samples)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    direct = {"timing": timing, "ldap_command_cpu_ms": round(cpu * 1000, 1),
              "wrong_password_rejected": not lab.direct_login(lab.file("wrong-password", secrets.token_hex(20)))}
    output = {"images": IMAGES, "ldap_packages": SAMBA_PACKAGES if lab.ad else LDAP_PACKAGES,
              "domain": "disposable Samba Active Directory" if lab.ad else "disposable OpenLDAP",
              "direct_ldap": direct, "providers": {}}
    probes = []
    for service, start, suffix in (("dex", lab.start_dex, ""), ("keycloak", lab.start_keycloak, "/realms/fixture")):
        origin = loopback_origin()
        start(origin)
        provider = Provider(lab, service, origin, origin + suffix)
        results, tokens = provider_results(provider, lab.ldap_uuid, samples)
        results["resources"] = lab.resources(service)
        output["providers"][service] = results
        if tokens is not None:
            probes.append((provider, results, tokens))
    original_uuid = lab.directory_entry()
    lab.rename_entry()
    try:
        output["direct_ldap"]["uuid_stable_after_dn_rename"] = lab.directory_entry() == original_uuid
        for provider, results, tokens in probes:
            renamed = provider.login()
            results["subject_stable_after_dn_rename"] = renamed is not None and (
                claims(renamed[1]["id_token"])["sub"] == claims(tokens["id_token"])["sub"])
    finally:
        lab.rename_entry(restore=True)
    active_probes = []
    for provider, results, _ in probes:
        _, current = provider.login()
        results["access_active_before_lock"] = provider.active(current["access_token"])
        active_probes.append((provider, results, current))
    lab.lock_account()
    output["direct_ldap"]["locked_account_rejected"] = not lab.direct_login()
    output["direct_ldap"]["bind_to_locked_account_rejected"] = run("ldapwhoami", *lab.ldap_bind, check=False).returncode != 0
    for provider, results, tokens in active_probes:
        results["locked_account_login_rejected"] = provider.login() is None
        results["existing_access_active_after_lock"] = provider.active(tokens["access_token"])
        results["existing_refresh_works_after_lock"] = provider.refresh(tokens)[0] == 200
    return output


def terminate(signum, _frame):
    raise SystemExit(128 + signum)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=20)
    parser.add_argument("--schema", choices=("openldap", "ad"), default="openldap")
    args = parser.parse_args()
    if not 3 <= args.samples <= 100:
        parser.error("--samples must be between 3 and 100")
    signal.signal(signal.SIGTERM, terminate)
    with ExitStack() as stack:
        directory = stack.enter_context(tempfile.TemporaryDirectory(prefix="c0-domain-auth-"))
        lab = Lab(stack, directory, args.schema)
        try:
            output = compare(lab, args.samples)
        except subprocess.CalledProcessError as error:
            # Arguments and subprocess output may contain fixture credentials.
            raise SystemExit(f"{error.cmd[0]} fixture command failed ({error.returncode})") from None
        except subprocess.TimeoutExpired as error:
            raise SystemExit(f"{error.cmd[0]} fixture command timed out") from None
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
