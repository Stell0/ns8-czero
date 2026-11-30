// Copyright (C) 2026 C0 contributors
// SPDX-License-Identifier: GPL-3.0-or-later
package main

import (
	"context"
	"encoding/base64"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"go.podman.io/image/v5/types"
)

func TestRegistrySelection(t *testing.T) {
	releaseDigest := "sha256:" + strings.Repeat("a", 64)
	ciDigest := "sha256:" + strings.Repeat("b", 64)
	for _, tc := range []struct {
		name, tags, channel, digest string
		private, authenticate       bool
		manifestError               bool
	}{
		{name: "release takes precedence across pages", tags: `"ci"`, channel: "release", digest: releaseDigest},
		{name: "ci fallback", tags: `"ci"`, channel: "ci", digest: ciDigest},
		{name: "both absent", tags: `"other"`},
		{name: "private registry", tags: `"ci"`, channel: "ci", digest: ciDigest, private: true, authenticate: true},
		{name: "private registry denies anonymous access", private: true},
		{name: "release lookup failure prevents fallback", tags: `"ci","release"`, channel: "release", manifestError: true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var manifests []string
			server := httptest.NewTLSServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				if tc.private {
					user, password, ok := r.BasicAuth()
					if !ok || user != "test" || password != "private" {
						w.Header().Set("WWW-Authenticate", `Basic realm="test"`)
						w.WriteHeader(http.StatusUnauthorized)
						return
					}
				}
				switch r.URL.Path {
				case "/v2/":
					w.WriteHeader(http.StatusOK)
				case "/v2/test/demo/tags/list":
					if r.URL.RawQuery != "" {
						fmt.Fprint(w, `{"tags":["release"]}`)
						return
					}
					if tc.digest == releaseDigest {
						w.Header().Set("Link", `</v2/test/demo/tags/list?last=ci>; rel="next"`)
					}
					fmt.Fprintf(w, `{"tags":[%s]}`, tc.tags)
				default:
					manifests = append(manifests, filepath.Base(r.URL.Path))
					if tc.manifestError {
						w.WriteHeader(http.StatusServiceUnavailable)
						return
					}
					digest := ciDigest
					if strings.HasSuffix(r.URL.Path, "/release") {
						digest = releaseDigest
					}
					w.Header().Set("Docker-Content-Digest", digest)
				}
			}))
			defer server.Close()
			host := strings.TrimPrefix(server.URL, "https://")
			sys := types.SystemContext{DockerInsecureSkipTLSVerify: types.OptionalBoolTrue}
			var privateAuth string
			if tc.authenticate {
				privateAuth = filepath.Join(t.TempDir(), "auth.json")
				auth := base64.StdEncoding.EncodeToString([]byte("test:private"))
				if err := os.WriteFile(privateAuth, fmt.Appendf(nil, `{"auths":{%q:{"auth":%q}}}`, host+"/test/demo", auth), 0600); err != nil {
					t.Fatal(err)
				}
			}
			selected, err := selectImage(context.Background(), sys, host+"/test/demo", privateAuth)
			server.Close()
			wantError := (tc.private && !tc.authenticate) || tc.manifestError
			if (err != nil) != wantError || selected.Digest != tc.digest || selected.Channel != tc.channel || selected.AuthFile != privateAuth {
				t.Fatalf("got %+v, %v", selected, err)
			}
			if tc.channel != "" && (len(manifests) != 1 || manifests[0] != tc.channel) || tc.channel == "" && len(manifests) != 0 {
				t.Fatalf("unexpected manifest lookups: %v", manifests)
			}
		})
	}
}

func TestRemappedRepositoryUsesPlatformCredentials(t *testing.T) {
	server := httptest.NewTLSServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		user, password, _ := r.BasicAuth()
		if user != "platform" || password != "private" {
			w.Header().Set("WWW-Authenticate", `Basic realm="test"`)
			w.WriteHeader(http.StatusUnauthorized)
			return
		}
		if r.Method == http.MethodHead {
			w.Header().Set("Docker-Content-Digest", "sha256:"+strings.Repeat("a", 64))
		} else {
			fmt.Fprint(w, `{"tags":["release"]}`)
		}
	}))
	defer server.Close()
	host := strings.TrimPrefix(server.URL, "https://")
	dir := t.TempDir()
	writeAuth := func(file, repository, credentials string) string {
		path := filepath.Join(dir, file)
		auth := base64.StdEncoding.EncodeToString([]byte(credentials))
		if err := os.WriteFile(path, fmt.Appendf(nil, `{"auths":{%q:{"auth":%q}}}`, repository, auth), 0600); err != nil {
			t.Fatal(err)
		}
		return path
	}
	platform := writeAuth("platform.json", host, "platform:private")
	private := writeAuth("auth.json", host+"/unrelated", "other:private")
	registries := filepath.Join(dir, "registries.conf")
	mapping := fmt.Appendf(nil, "[[registry]]\nprefix = \"logical.example/test/demo\"\nlocation = %q\ninsecure = true\n", host+"/test/demo")
	if err := os.WriteFile(registries, mapping, 0600); err != nil {
		t.Fatal(err)
	}
	sys := types.SystemContext{AuthFilePath: platform, SystemRegistriesConfPath: registries}
	selected, err := selectImage(context.Background(), sys, "logical.example/test/demo", private)
	if err != nil || selected.AuthFile != platform || selected.Channel != "release" {
		t.Fatalf("expected the platform credential, got %+v, %v", selected, err)
	}
}

func TestUnqualifiedRepositoryIsRejected(t *testing.T) {
	if _, err := selectImage(context.Background(), types.SystemContext{}, "private/demo", ""); err == nil || err.Error() != "fully qualified repository required" {
		t.Fatalf("expected unqualified name rejection, got %v", err)
	}
}

func TestMissingExplicitRegistryAuthIsRejected(t *testing.T) {
	sys := types.SystemContext{AuthFilePath: filepath.Join(t.TempDir(), "missing.json")}
	if _, err := selectImage(context.Background(), sys, "registry.invalid/demo", ""); !os.IsNotExist(err) {
		t.Fatalf("expected authentication file error, got %v", err)
	}
}
