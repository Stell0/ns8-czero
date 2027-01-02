# Custom application hosting, contract 1

This candidate adds an **NS8 operator CLI**, separate from C0's REST/MCP knowledge
service. Release and native acceptance are tracked in [PLAN](../PLAN.md).
An installer must check `czero-custom-app contract` before changing an instance.
Contract 1 accepts one digest-pinned container and one named data volume per app.
It supports up to 32 registered applications, including removed registrations
whose data is retained. It has no sidecars, deployment hooks or marketplace.

## Trust and storage

Applications share C0's Unix account and its administrative trust boundary.
Install only trusted images. Each app has its own Podman network, loopback HTTP
port, systemd service, private environment and named volume. It receives neither
the Podman socket nor C0's files or database credentials. Supply scoped C0 API
credentials and explicit space selectors; connect to C0 using its HTTPS endpoint.
Network separation does not make mutually untrusted code safe within one account.

Persistent registration is `state/custom-apps/<id>/record.json`. Each immutable
deployment directory contains a manifest and a private `environment` file.
Updates retain the previous deployment record and image identity. Generated
`c0app-<id>.service` units and `c0app-<id>-data` volumes never reuse packaged C0
names. Inspection returns deployment and health metadata, never configuration
values. Application stdout/stderr goes to journald under `c0app-<id>`; applications
are responsible for sanitizing their own logs.

## Install and operate

Run as the NS8 administrator, replacing `czero1` with the intended instance:

```sh
runagent -m czero1 czero-custom-app contract
runagent -m czero1 czero-custom-app install /path/to/manifest.json --secrets-dir /path/to/private-files
runagent -m czero1 czero-custom-app start support-bot
runagent -m czero1 czero-custom-app inspect support-bot
runagent -m czero1 czero-custom-app list
runagent -m czero1 czero-custom-app check-updates
runagent -m czero1 czero-custom-app pin support-bot
runagent -m czero1 czero-custom-app unpin support-bot
runagent -m czero1 czero-custom-app stop support-bot
runagent -m czero1 czero-custom-app update /path/to/replacement.json --secrets-dir /path/to/private-files
runagent -m czero1 czero-custom-app remove support-bot
```

Input paths must be readable by that module account. Secret files must be regular
files, mode 0600, with one nonempty line. The manifest maps environment names to
basenames in the explicitly selected secret directory. Files are copied into the
private deployment environment; later changes to source files do not change a
running application. Pass the complete desired configuration again when updating.
Never place secrets in Git or in the NS8 shared environment/Redis store.

Installation starts stopped unless `--start` is supplied. Start verifies HTTP 200
at the readiness path before enabling reboot startup. Readiness uses loopback,
does not follow redirects, and does not use ambient HTTP proxies. A configured
hostname creates a distinct Traefik route with HTTPS redirection and verified
Let's Encrypt provisioning. DNS must already point to this node. Route identity
or hostname conflicts fail; a restore creates its route only on explicit start.
`inspect` reports running and ready independently of C0's own runtime status.

The [schema](../imageroot/etc/custom-app-v1.schema.json) and
[minimal reference manifest](../examples/custom-app/manifest.json) describe all
fields. The reference uses the upstream unprivileged nginx image, with its image
identity verified through the registry. It serves a persistent document directory
and has no external write credentials. It is a hosting demonstration, not the
support bot. Native acceptance uses two independent copies with synthetic files.

NS8 reserves 33 TCP ports on a new C0 instance: one for C0 and 32 app slots. An
upgraded instance keeps C0's original port and obtains the additional pool through
`agent.allocate_ports(..., keep_existing=True)`. The private allocation receipt is
host-specific and excluded from backups. An interrupted allocation is marked
uncertain and is never repeated automatically. An operator must reconcile the
module's actual native allocation before repairing that receipt; never deallocate
all C0 ports to repair one app. Removing an app retains its slot and data; installing
the same ID again reuses them. Module removal releases the module's native pool.

## Private registry images

Configure registry credentials in Podman under the C0 module account. C0's
`CZERO_GITHUB_TOKEN_FILE` is for the source worker's GitHub API requests and does
not authenticate image pulls.

For a private GitHub Container Registry image, create a personal access token
(classic) with only `read:packages`. The GitHub account must have read access to
the package, either directly or through inherited repository access. Authorize
the token for organization SSO when required. See [GitHub's registry authentication
guide](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#authenticating-with-a-personal-access-token-classic).

From the NS8 node, pass the token over standard input from a private file or a
password manager. Replace `GITHUB_USERNAME` and the example path:

```sh
runagent -m czero1 sh -c '
    umask 077
    auth_dir="${XDG_CONFIG_HOME:-$HOME/.config}/containers"
    mkdir -p "$auth_dir" &&
        podman login --authfile "$auth_dir/auth.json" --username "$1" --password-stdin ghcr.io &&
        chmod 0600 "$auth_dir/auth.json"
' sh GITHUB_USERNAME < /path/to/private/ghcr-token
```

This uses Podman's persistent configuration directory. The default login file
under the runtime directory is temporary. Keep registry credentials out of
application manifests, container environments and the shared NS8 configuration.
Provision the registry login again on a clean restore destination before
restoring an app that uses a private image. See the [Podman login
options](https://docs.podman.io/en/latest/markdown/podman-login.1.html) and
[credential lookup order](https://github.com/containers/image/blob/main/docs/containers-auth.json.5.md).

NS8's `runagent` can set `REGISTRY_AUTH_FILE` to the shared NS8 registry
configuration. Select the module account's private file explicitly for hosting
commands that pull images, including `install`, `update`, and `restore`:

```sh
runagent -m czero1 sh -c '
    export REGISTRY_AUTH_FILE="${XDG_CONFIG_HOME:-$HOME/.config}/containers/auth.json"
    exec czero-custom-app "$@"
' sh install /path/to/manifest.json --secrets-dir /path/to/private-files
```

For an NS8-managed restore, provision access through the destination's NS8
registry configuration before starting the restore.

## Updates and recovery

Each C0 instance checks its hosted apps nightly between 04:00 and 05:00
node-local time. Existing and new registrations follow this policy when enabled and
running. The publisher's `release` tag takes precedence over `ci` in the app's
current repository. A successful tag listing must confirm that `release` is absent
before C0 selects `ci`. Registry errors and missing tags leave the current image
in place. Automatic lookup requires a fully qualified repository in the active manifest.
C0 resolves the selected tag to a digest and skips deployment if it
already matches, including when a running CI image is promoted to `release`.

`check-updates` previews selection without pulling images or changing app state.
`apply-updates` runs the same operation as the timer. The updater uses the module
account's persistent OCI login when it has credentials for the selected
repository, or falls back to the NS8 registry configuration. A custom `REGISTRY_AUTH_FILE` takes precedence. The systemd journal
for `czero-custom-app-updates.service` records each outcome with the app, selected
channel, current image and candidate digest when available.

`pin` keeps the current digest out of nightly replacement. `unpin` restores the
nightly policy. Pins survive manual deployment, backup and restore. Automatic
replacement uses the active manifest and private environment, so original secret
input files can be removed after install. A failed replacement suspends further
automatic updates for that app and exposes its candidate through
`inspect.update_failed_image`. After operator recovery, a successful explicit
start or compatible-image update clears the suspension. A manual update of a
stopped app still requires an explicit start. A pin remains in effect until the
operator unpins it.

Custom image updates are independent from C0 upgrades. Install and update pull
the manifest's pinned digest before starting or replacing the app. The pull can
take up to ten minutes. An update completes the pull before stopping the old
container, then starts the replacement on the same volume. Normal systemd starts
use the pinned image in local storage when available. The readiness check after
launch has its own 60-second window. A stopped application stays stopped. A failed replacement retains its
deployment and reports failure. The replacement becomes enabled at boot after it
passes readiness. Before replacement registration is published, recovery can resume
the previous service if it was running or restarting. After publication, recovery
keeps the replacement selected and leaves an interrupted deployment stopped and
disabled. Reverting requires an explicit compatible manifest or a verified data
restore chosen by the operator because the replacement may have migrated its data.

An application install selects its port before creating a volume. If interrupted
after creation, recovery retains the volume and port for the same ID when the
volume's deployment label matches the private journal. Retry with `install`.
Recovery preserves unrelated volumes and discards unpublished private configuration
when the interrupted attempt has no volume to retain.

All CLI mutations take an account-local lock. Deployments use the recovery record
to reconcile interrupted changes. Backup and C0 maintenance also leave a
durable recovery record that blocks app mutations between native lifecycle steps.
C0 updates quiesce apps, preserve manifests/configuration/volumes, regenerate units
and resume the previously running set. `regenerate` recreates units without changing
image identities or starting services. App failures remain visible separately.

If a process or machine stops during deployment or maintenance, the recovery timer checks the
recorded owner PID, process start identity and boot ID. It restores C0's writer
states first, then the saved running apps. An active owner prevents recovery.
App changes and hosted updates wait until both backup recovery records are gone.
Between recovery attempts, `inspect` reports `recovery_required`. The operator can run:

```sh
runagent -m czero1 czero-custom-app recover
```

Use this command after an interrupted standalone database dump. The recovery
timer leaves standalone dumps for explicit recovery.
Do not delete a recovery record merely to unblock changes. Verify the original
operation has ended and complete recovery. A failed hook or health check does not
constitute a successful backup, restore or update.

## Native backup and restore

Use NS8's encrypted off-machine backups. A local volume cannot recover a lost
machine. C0's native dump procedure records and stops custom apps, then quiesces
C0's SQL/file writers. It exports each app volume to
`state/custom-app-backup/<id>.tar`, records the exact manifest generation, digest
and SHA-256, and includes that directory plus `state/custom-apps` in the same
Restic backup. It does not change NS8 Core's backup machinery.

Allow free temporary disk space at least equal to the sum of all app volume
exports plus the C0 PostgreSQL dump, with operating headroom. App and C0 writes
are unavailable from quiescing until the native backup copy and cleanup finish.
Each app must honor its shutdown timeout; the container is terminated after the
configured grace period. An application must recover interrupted work on startup.
Backup refuses to quiesce a running or pending hosted app while C0 is inactive.
If an interrupted legacy backup recorded C0 as inactive with hosted apps still
registered to run, explicitly start C0 before retrying recovery.
Backup also refuses hosted apps with a stop in progress or with a pending job
whose intent cannot be confirmed. Every hosted service stopped by the backup
must be inactive and job-free before the database dump and volume exports.
If a stopped service fails this check, preparation aborts and leaves both
recovery records for cleanup. A service that was already failed and job-free
remains untouched.

Cleanup restores prior service states, including pending automatic restarts, and
removes the backup's temporary exports. Explicitly stopped applications stay
stopped. Cleanup verifies that temporary PostgreSQL or pod units it stops reach
job-free inactivity, including PostgreSQL when the pod stop propagates. An
unconfirmed shutdown keeps the recovery records for retry. Dump/export failures
attempt cleanup immediately. Some NS8 backup failures can exit before cleanup,
leaving recovery to the durable records and timer. Cleanup keeps the hosted
journal and exports until the saved apps pass
readiness and C0 activation is reconciled. A hosted start can wake an enabled
timer even while C0 is already running. After each hosted start, cleanup
restores the pause for timers that were idle before the start and preserves
independently active or queued timers. It does this before polling the hosted
app's readiness. Cleanup also records those pauses and the hosted services'
restart counts while it waits for readiness. When it observes an automatic
restart in the same C0 invocation, including on a later recovery attempt, it
rechecks the timers that were last observed idle and verifies the restarted
app's readiness. After readiness checks, cleanup verifies that every resumed
service is active and has no pending systemd job. A service still restarting or
waiting on a job keeps the recovery records available for retry.
If export or record removal is interrupted, recovery can finish on the next attempt.

Restore validates the complete inventory and archive checksums before importing
any app volume. It checks all destination receipts and volumes before allocating
ports or changing app registrations, then rechecks each destination before import.
A matching receipt and existing destination volume skip the import on replay.
If the receipt matches and Podman confirms the volume is missing, restore stops
with `restore_volume_recovery_required`. Preserve
`state/custom-app-backup/<id>.tar` and `state/custom-app-restored-<id>.json` for
operator recovery. An indeterminate volume lookup with a matching receipt stops
with `registered_volume_unavailable`. A mismatched receipt or an existing volume
without a receipt also blocks restore. Keep the archive and any receipt for
investigation in these cases as well.
Module update and update recovery preserve retained restore evidence.
Active registrations require their exact image; unavailable images fail explicitly.
Removed registrations restore their retained data without pulling an obsolete image
or recreating a service. The destination
gets its own port allocation and generated units; all restored apps remain disabled
and stopped. No custom route is activated until `start`, preventing external writes
from a restored copy before operator reconciliation. Choose unused destination
hostnames before activating if the original remains available.

Start and automatic launch check that the registered volume exists. Launch uses
a named volume with SELinux relabeling and Podman's first-use ownership and copy-up
behavior. Podman versions that implicitly create missing named volumes can still
create a replacement if the volume is removed between the check and container
creation. Keep volume maintenance outside app launches and restarts.

Removing an app keeps its data and private deployment history. Removing **C0**
removes the entire shared Unix account and its app data. Export a verified native
backup before module removal. Restoring C0 also restores its registered apps, not
only the knowledge database; coordinate maintenance with their owners.

## Acceptance

Focused tests exercise validation, isolation, port uncertainty, route ownership,
update failure, cold export, failed recovery and stopped/checksummed restore.
The existing native Debian/Rocky suite now installs two synthetic apps, updates
one image, preserves both through C0 update and user-manager restart, injects an
export failure, abandons a prepared backup, then restores a native encrypted
backup into a clean module slot and verifies retained data/configuration. The
nightly update fixture uses a disposable registry and observes a real timer
activation, running digest, health and private environment after replacement.
Robot dry runs and mocked tests do not establish that native acceptance.

## Node Grafana dashboard

An operator can include one exported Grafana dashboard object in the optional
`grafana_dashboard` manifest field. The host registers this object in the NS8
metrics module dashboard registry on install, update and restore. Give the
dashboard a title and panels, use datasources available on the node, and keep
its serialized size within 256 KiB. Each module and application pair uses a
stable UID and a title prefixed with that pair to avoid collisions in Grafana.
Omitting the field on update or removing the application withdraws its Metrics
registration. NS8 Metrics retains dashboards that Grafana has already provisioned.
Failed registration changes are retried by C0's recovery timer. Dashboard JSON
is visible to Grafana users. Keep credentials in the application's secret files.
