#!/usr/bin/env bash
# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

# Enable browser tests in the shared runner without enabling the PR publisher.
runner=$(mktemp)
trap 'rm -f -- "$runner"' EXIT
curl --output "$runner" --fail --silent --show-error --retry 3 \
  https://raw.githubusercontent.com/NethServer/ns8-github-actions/ffd0c0cbcc4960a140d2999a8a89673530263197/scripts/test-module.sh
RUN_UI_TESTS=true bash "$runner" "$@"
