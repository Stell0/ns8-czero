# C0 domain authentication feasibility

The fixture compares a directory lookup and password bind with full OIDC
authorization-code and token exchanges through Dex and Keycloak. It uses
a disposable OpenLDAP or Samba Active Directory domain and separate Dex and Keycloak databases in one
disposable PostgreSQL container. Provider and directory ports publish on
loopback and the containers use a fresh Docker network. HTTP and simple
LDAP are limited to this fixture.

Run on Linux amd64 with Docker, Python 3, OpenLDAP client commands
(`ldapsearch`, `ldapwhoami`, `ldapmodify`), and enough container storage.
Pull the pinned image references from `IMAGES` in
[compare.py](compare.py) before running. The directory container downloads
its pinned Alpine packages at startup. The probe removes its containers,
network, database volumes and temporary settings on exit. Docker may retain
downloaded image layers.

```sh
python3 tests/development/domain-auth/compare.py --samples 20
python3 tests/development/domain-auth/compare.py --schema ad --samples 20
```

The HTTP client follows provider login form redirects and checks callback
state and token nonce. It reports only assertions and measurements. The
claims reported are decoded from responses issued by the isolated provider.
They are evidence about the shape of the provider responses. The probe
does not authenticate those tokens as C0 or populate a C0 database.

The login durations include local HTTP and LDAP work for the two providers,
and command startup, lookup and bind for the direct path. Each measurement
discards one warm-up and uses a fresh cookie jar per OIDC login. Provider CPU is a
short Docker activity sample and memory is Docker's working-set estimate.
The direct result includes the cumulative child CPU time for the LDAP commands
across the warm-up and timed samples.
The provider disk figures include its image, writable layer and PostgreSQL
database. The common directory and PostgreSQL container are excluded from
the per-provider figures. Direct LDAP introduces no provider process or
provider database. These are local comparisons, not measurements of the
C0 HTTP login flow or the native NS8 pod.

The current adapter checks `ldap_uuid` on both tokens, requires a Bearer
access-token claim and uses authenticated introspection for existing
renewable authority. Include these checks, both directory schemas,
disabled accounts, account switching and session-bound versus background
authority in a decision to select a provider. The fixture records provider
logout, refresh and revocation separately from directory account state.
The direct command checks password acceptance, wrong-password rejection and
disabled-account rejection. Application-side throttling, password handling in
the C0 web flow and ongoing directory validity are part of native acceptance.

## Results on upstream base `a4ee08a`

OpenLDAP 2.6.15, Dex 2.46.1 and the NS8 Keycloak 26.7.4 image ran against
the same disposable directory. The table shows 20 warm login samples on
one Linux amd64 host. Bytes are exact container and database measurements.

| Path | Median / p95 | Provider memory | CPU snapshot | Image / writable layer / database (bytes) |
| --- | ---: | ---: | ---: | ---: |
| Direct LDAP lookup and bind | 16.2 / 17.2 ms | — | 288.4 ms across 21 invocations of lookup and bind | — |
| Dex | 48.4 / 56.6 ms | 17.99 MiB | 0.00% | 50,565,696 / 8,192 / 8,206,003 |
| Keycloak | 84.2 / 101.2 ms | 562 MiB | 0.37% | 277,712,328 / 94,208 / 13,842,099 |

Direct LDAP rejected an incorrect password and a locked account. The
directory UUID survived a DN rename. Both providers required PKCE,
preserved their subject across the rename, introspected a valid access
token and renewed an offline refresh credential. Both rejected a new login
to the locked account, while their previously issued offline credentials
still refreshed in the tested configuration.

Dex returned the OpenLDAP UUID in its federated identity claim. It omitted
the `ldap_uuid` and access-token `typ: Bearer` claims C0 requires, and its
token responses did not return the `offline_access` scope C0 checks.
Dex supplied a logout endpoint with its sessions enabled and completed the
logout redirect. It advertised no HTTP token revocation endpoint. Keycloak
advertised revocation and rejected an owned refresh token after revocation.

With Samba 4.23.14, direct lookup and bind took 54.7 ms median and 59.1 ms
p95, using 286.8 ms child CPU across 21 invocations. Keycloak took
125.1 ms median and 145.7 ms p95, with 584.4 MiB memory, a 0.39% CPU
snapshot and 13,924,019 database bytes. Keycloak matched the canonical
directory UUID, completed logout and revoked its refresh token. The direct
path rejected the wrong password and a disabled user, and the UUID
survived a DN rename.

In the same Samba fixture, Dex received the binary `objectGUID` and PostgreSQL
rejected its storage as an invalid UTF-8 string (SQLSTATE `22021`). C0 needs
that GUID as a canonical UUID across providers. A login name or DN cannot
substitute for the GUID.

Dex 2.46.1 in the tested configuration is ineligible for cutover. Direct
LDAP remains a candidate pending the C0 password flow and authority tests.
The fixture is a provider comparison. C0 installation, migration and the
existing OAuth and API key contracts still require native proof.

## Rocky Linux pod smoke test

Run [pod-smoke.sh](pod-smoke.sh) as the module agent of an isolated C0
instance with an existing user-domain binding.

```sh
runagent -m czeroN bash -s < tests/development/domain-auth/pod-smoke.sh
```

On Rocky Linux 9.9, the existing C0 pod reached the NS8 OpenLDAP proxy over
its Podman host gateway. The configured owner UUID matched the directory
entry in a separate read-only lookup. The script generated the Dex
connector configuration from the selected directory schema, started Dex
and a disposable PostgreSQL inside the pod, and verified 13 tables in the
Dex database. Discovery advertised S256, introspection and logout.
The launcher left the existing C0 services running and removed the
temporary containers, configuration and database after the probe.
No live directory credentials were supplied to the probe.

Repository [local CI](https://github.com/Stell0/ns8-czero/actions/runs/50783486961)
on the exact base stopped at the frontend dependency audit, before the
browser and PostgreSQL test steps. The latest native base run already had
failures in the Debian update and Rocky install jobs.
[Base lifecycle run](https://github.com/Stell0/ns8-czero/actions/runs/47133279030)

## Native cutover criteria

- Use disposable Debian 13 and Rocky Linux 9 fixtures to compare the
  actual C0 pod and `ldapproxy` transport with trusted HTTPS.
- Prove identity continuity using immutable directory UUIDs, including
  canonical little-endian decoding of Active Directory's binary
  `objectGUID` and continuity across a username change. Reject ambiguous
  mappings before cutover.
- Exercise interactive logout, account switching, remembered sign-in,
  background access, disabled directory users and provider unavailability
  through C0. Verify real ChatGPT and Claude authorization, reading,
  refresh and revocation.
- Rehearse a supported update and restore from the genuine predecessor.
  Preserve the selected domain, owner UUID, account IDs, admissions,
  roles, blocks, space grants and approved clients. Revoke predecessor
  sessions and delegated OAuth authority atomically at cutover.
- Personal API keys store a digest and a configuration binding derived
  from the issuer, client ID, secret and resource. Require the exact old
  binding and same module instance, account UUID, resource, role and
  space revisions before rebinding still-valid rows. Check both helpful
  positive controls and denied requests, including revoked and expired
  keys. Preserve the original scope ceiling and expiry.
- Document Keycloak REST bearer clients and require operator review of
  migration eligibility. Block automatic cutover when MFA or federation
  policies are mandatory or eligibility cannot be established.
