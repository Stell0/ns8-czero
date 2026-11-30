// Copyright (C) 2026 C0 contributors
// SPDX-License-Identifier: GPL-3.0-or-later
package main

import (
	"context"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"slices"
	"time"

	"go.podman.io/image/v5/docker"
	"go.podman.io/image/v5/pkg/docker/config"
	"go.podman.io/image/v5/pkg/shortnames"
	"go.podman.io/image/v5/pkg/sysregistriesv2"
	"go.podman.io/image/v5/types"
)

type candidate struct {
	Channel  string `json:"channel"`
	Digest   string `json:"digest"`
	AuthFile string `json:"auth_file,omitempty"`
}

func selectImage(ctx context.Context, sys types.SystemContext, repository, privateAuth string) (candidate, error) {
	if sys.AuthFilePath != "" {
		if _, err := os.Stat(sys.AuthFilePath); err != nil {
			return candidate{}, err
		}
	}
	// An unqualified installed name may be bound to a Podman alias.
	if shortnames.IsShortName(repository) {
		return candidate{}, fmt.Errorf("fully qualified repository required")
	}
	ref, err := docker.ParseReference("//" + repository)
	if err != nil {
		return candidate{}, err
	}
	registry, err := sysregistriesv2.FindRegistry(&sys, ref.DockerReference().Name())
	if err != nil {
		return candidate{}, err
	}
	if registry != nil {
		if registry.Blocked {
			return candidate{}, fmt.Errorf("registry blocked")
		}
		// Publishers move tags in the primary repository. Mirrors can still
		// serve the immutable digest to Podman during the pull.
		sources, err := registry.PullSourcesFromReference(ref.DockerReference())
		if err != nil {
			return candidate{}, err
		}
		primary := sources[len(sources)-1]
		ref, err = docker.NewReference(primary.Reference)
		if err != nil {
			return candidate{}, err
		}
		repository = primary.Reference.Name()
		if primary.Endpoint.Insecure {
			sys.DockerInsecureSkipTLSVerify = types.OptionalBoolTrue
		}
	}
	if privateAuth != "" {
		if _, err := os.Stat(privateAuth); err == nil {
			private := sys
			private.AuthFilePath = privateAuth
			credentials, err := config.GetCredentialsForRef(&private, ref.DockerReference())
			if err != nil {
				return candidate{}, err
			}
			if credentials != (types.DockerAuthConfig{}) {
				sys = private
			}
		} else if !os.IsNotExist(err) {
			return candidate{}, err
		}
	}
	// A complete, authorized tag listing confirms absence even on registries
	// that hide private repositories behind a 404 on manifest requests.
	tags, err := docker.GetRepositoryTags(ctx, &sys, ref)
	if err != nil {
		return candidate{}, err
	}
	for _, channel := range []string{"release", "ci"} {
		if slices.Contains(tags, channel) {
			tagged, err := docker.ParseReference("//" + repository + ":" + channel)
			if err != nil {
				return candidate{}, err
			}
			digest, err := docker.GetDigest(ctx, &sys, tagged)
			return candidate{Channel: channel, Digest: digest.String(), AuthFile: sys.AuthFilePath}, err
		}
	}
	return candidate{}, nil
}

func main() {
	if len(os.Args) != 2 {
		os.Exit(2)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	sys := types.SystemContext{AuthFilePath: os.Getenv("REGISTRY_AUTH_FILE")}
	var privateAuth string
	if sys.AuthFilePath == "" || sys.AuthFilePath == "/etc/nethserver/registry.json" {
		if directory, err := os.UserConfigDir(); err == nil {
			privateAuth = filepath.Join(directory, "containers/auth.json")
		}
	}
	selected, err := selectImage(ctx, sys, os.Args[1], privateAuth)
	if err != nil {
		// Registry errors can include arbitrary response bodies or credential URLs.
		selected.Digest = ""
		selected.AuthFile = ""
		_ = json.NewEncoder(os.Stdout).Encode(selected)
		fmt.Fprintln(os.Stderr, "registry_lookup_failed")
		os.Exit(1)
	}
	if err := json.NewEncoder(os.Stdout).Encode(selected); err != nil {
		os.Exit(1)
	}
}
