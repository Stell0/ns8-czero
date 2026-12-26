#!/bin/bash

#
# Copyright (C) 2023 Nethesis S.r.l.
# SPDX-License-Identifier: GPL-3.0-or-later
#

# Terminate on error
set -euo pipefail

# Prepare variables for later use
images=()
# The image will be pushed to GitHub container registry
repobase="${REPOBASE:-ghcr.io/stell0}"
repobase="${repobase,,}"
# Configure the image name
reponame="czero"
imagetag="${IMAGETAG:-latest}"
imagetag="${imagetag//\//-}"
checkout=$(pwd -P)
revision=$(git rev-parse HEAD)
if [[ -n "${GITHUB_SHA:-}" && "$GITHUB_SHA" != "$revision" ]]; then
    echo "Build checkout does not match GITHUB_SHA" >&2
    exit 2
fi

# Released/tagged Core is the default. Upstream development CI opts in to local.
core_source="${CZERO_CORE_SOURCE:-released}"
case "$core_source" in released|local) ;; *) echo "Invalid Core source" >&2; exit 2 ;; esac

# Build the versioned C0 application separately so the NS8 module image stays
# a small shell containing actions, metadata and its administrator UI.
buildah build \
    --file containers/czero-app/Containerfile \
    --build-arg "CZERO_CORE_SOURCE=${core_source}" \
    --force-rm \
    --layers \
    --jobs "$(nproc)" \
    --tag "${repobase}/czero-app" \
    --tag "${repobase}/czero-app:${imagetag}" \
    --label="org.opencontainers.image.source=https://github.com/${GITHUB_REPOSITORY:-Stell0/ns8-czero}" \
    --label="org.opencontainers.image.revision=${revision}" \
    --label="org.opencontainers.image.licenses=GPL-3.0-or-later" \
    --label="org.opencontainers.image.title=C0 application runtime" \
    .

# Small derived image: upstream PostgreSQL/vector runtime without PGXS tools.
buildah build --file containers/czero-postgres/Containerfile --force-rm --layers \
    --tag "${repobase}/czero-postgres" --tag "${repobase}/czero-postgres:${imagetag}" \
    --label="org.opencontainers.image.source=https://github.com/${GITHUB_REPOSITORY:-Stell0/ns8-czero}" \
    --label="org.opencontainers.image.revision=${revision}" \
    --label="org.opencontainers.image.licenses=GPL-3.0-or-later" \
    --label="org.opencontainers.image.title=C0 PostgreSQL and pgvector runtime" \
    .

cleanup() {
    local status=$? cleanup_status=0 signal_status= cidfile
    # Finish cleanup before returning the original failure or a new signal status.
    trap 'signal_status=${signal_status:-130}' INT
    trap 'signal_status=${signal_status:-143}' TERM
    trap - EXIT
    for cidfile in "$build_dir/module.cid" "$build_dir/node.cid"; do
        if [[ -s "$cidfile" ]]; then
            buildah rm -- "$(<"$cidfile")" || cleanup_status=$?
        fi
    done
    rm -rf -- "$build_dir" || cleanup_status=$?
    trap '' INT TERM
    if ((status == 0)); then
        status=${signal_status:-$cleanup_status}
    fi
    exit "$status"
}
build_dir=$(mktemp -d)
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -- "$build_dir/output"

echo "Build static UI files with node..."
buildah from --cidfile "$build_dir/node.cid" \
    -v "$checkout:/usr/src:Z" \
    -v "$build_dir/output:/build-output:Z" \
    docker.io/library/node:24.21.0-slim >/dev/null
node_builder=$(<"$build_dir/node.cid")
buildah run \
    --workingdir=/usr/src/ui \
    --env="NODE_OPTIONS=--openssl-legacy-provider" \
    "$node_builder" \
    sh -c 'corepack enable && yarn install --immutable && yarn build --dest /build-output/ui'
if [[ ! -s "$build_dir/output/ui/index.html" ]]; then
    echo "Node builder did not produce the administrator UI" >&2
    exit 1
fi

buildah from --cidfile "$build_dir/module.cid" scratch >/dev/null
container=$(<"$build_dir/module.cid")
# Add imageroot directory to the container image
buildah add "${container}" imageroot /imageroot
CGO_ENABLED=0 go -C tools/registry-digest build -mod=readonly -trimpath -o "$build_dir/czero-registry-digest" .
buildah add "${container}" "$build_dir/czero-registry-digest" /imageroot/bin/czero-registry-digest
buildah add "${container}" "$build_dir/output/ui" /ui
# Setup the entrypoint, ask to reserve one TCP port with the label and set a rootless container
buildah config --entrypoint=/ \
    --label="org.opencontainers.image.source=https://github.com/${GITHUB_REPOSITORY:-Stell0/ns8-czero}" \
    --label="org.opencontainers.image.revision=${revision}" \
    --label="org.opencontainers.image.licenses=GPL-3.0-or-later" \
    --label="org.opencontainers.image.title=C0 (Czero) NS8 module" \
    --label="org.nethserver.authorizations=traefik@node:routeadm node:portsadm cluster:accountconsumer idp@any:clientadm" \
    --label="org.nethserver.tcp-ports-demand=33" \
    --label="org.nethserver.rootfull=0" \
    --label="org.nethserver.volumes=czero-db-data czero-sources" \
    --label="org.nethserver.images=${repobase}/czero-app:${imagetag} ${repobase}/czero-postgres:${imagetag}" \
    "${container}"
# Commit the image
buildah commit "${container}" "${repobase}/${reponame}"

# Append the image URL to the images array
images+=("${repobase}/czero-app" "${repobase}/czero-postgres" "${repobase}/${reponame}")

#
# NOTICE:
#
# It is possible to build and publish multiple images.
#
# 1. create another buildah container
# 2. add things to it and commit it
# 3. append the image url to the images array
#

#
# Setup CI when pushing to Github. 
# Warning! docker::// protocol expects lowercase letters (,,)
if [[ -n "${CI:-}" ]]; then
    # Set output value for Github Actions
    printf "images=%s\n" "${images[*],,}" >> "${GITHUB_OUTPUT}"
else
    # Just print info for manual push
    printf "Publish the images with:\n\n"
    for image in "${images[@],,}"; do printf "  buildah push %s docker://%s:%s\n" "${image}" "${image}" "${imagetag}" ; done
    printf "\n"
fi
