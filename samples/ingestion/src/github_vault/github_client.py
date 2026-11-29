# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Official REST reads with durable per-page caching and bounded retries."""
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from .state import atomic, digest, log, now, read
from c0_ingest.http import open_url


class GitHubError(RuntimeError):
    def __init__(self, message, status=None, retryable=True, retry_at=None):
        super().__init__(message)
        self.status = status
        self.retryable = retryable
        self.retry_at = retry_at


class BudgetExceeded(GitHubError):
    pass


def token():
    value = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not value and shutil.which("gh"):
        proc = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
        if proc.returncode == 0:
            value = proc.stdout.strip()
    return value


class GitHub:
    def __init__(self, cache, config, resume=True, opener=None, sleeper=time.sleep, *, anonymous=False, preserve_bodies=False, max_response_bytes=8*1024*1024, request_timeout=40, authorized_private_repository=None, confirmed_pages=None):
        self.cache = Path(cache)
        self.confirmed_pages = confirmed_pages
        self.config = config
        self.resume = resume
        self.opener = opener or open_url
        self.sleep = sleeper
        self.token = None if anonymous else token()
        if authorized_private_repository is not None and (type(authorized_private_repository) is not str
                or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}',authorized_private_repository)
                or anonymous or not self.token):raise GitHubError('Private repository collection requires explicit repository authorization and existing authentication',retryable=False)
        self.authorized_private_repository=authorized_private_repository
        self.preserve_bodies = preserve_bodies
        self.max_response_bytes = max_response_bytes
        self.request_timeout = request_timeout
        self.requests = 0
        self.cached = 0
        self.core_remaining = None

    def get(self, path, params=None, *, fresh=False):
        url = path if path.startswith("https://") else "https://api.github.com" + path
        if params:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != "api.github.com" or parsed.username or parsed.fragment:
            raise GitHubError("refusing non-GitHub API URL")
        prefix='/repos/'+self.authorized_private_repository.casefold() if self.authorized_private_repository else ''
        if prefix:
            decoded=urllib.parse.unquote(parsed.path).casefold()
            if (decoded!=prefix and not decoded.startswith(prefix+'/')) or '\\' in decoded or any(part in ('.','..') for part in decoded.split('/')):
                raise GitHubError('Private source request is outside its authorized repository',retryable=False)
        target = self.cache / (digest([url, True]) + ".json" if self.preserve_bodies else digest(url) + ".json")
        if prefix:target=self.cache/(digest([url,self.preserve_bodies,prefix])+'.json')
        content_response = "/git/blobs/" in parsed.path or parsed.path.endswith("/readme")
        saved = None
        if self.resume and not fresh and parsed.path != "/user" and not content_response:
            saved = read(target)
            if saved is None and self.confirmed_pages is not None:
                saved = read(self.confirmed_pages / target.name)
        if prefix and urllib.parse.unquote(parsed.path).casefold()==prefix:saved=None # Recheck remote access before collecting cached private pages.
        if saved and saved.get("excluded_private"):
            raise GitHubError("private repository excluded", retryable=False)
        if saved and isinstance(saved.get("body"), dict) and saved["body"].get("incomplete_results"):
            saved = None
        if saved is not None:
            self.cached += 1
            if parsed.path == "/user":
                return {k: saved["body"][k] for k in ("login", "id", "html_url", "type") if k in saved["body"]}, saved["next"]
            return saved["body"], saved["next"]
        if self.requests >= self.config["max_requests"]:
            raise BudgetExceeded("configured GitHub request budget reached; resume with a larger budget")
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "github-vault/0.1", "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        for attempt in range(self.config["max_retries"] + 1):
            if self.requests >= self.config["max_requests"]:
                raise BudgetExceeded("configured GitHub request budget reached")
            self.requests += 1
            try:
                with self.opener(urllib.request.Request(url, headers=headers), timeout=self.request_timeout) as response:
                    remaining = response.headers.get("X-RateLimit-Remaining")
                    if response.headers.get("X-RateLimit-Resource") == "core" and remaining and remaining.isdecimal():
                        self.core_remaining = int(remaining)
                    raw=response.read(self.max_response_bytes+1)
                    if len(raw)>self.max_response_bytes:raise GitHubError('GitHub response size limit reached',retryable=False)
                    body = json.loads(raw)
                    following = None
                    for part in response.headers.get("Link", "").split(","):
                        if 'rel="next"' in part:
                            following = part.split("<")[1].split(">")[0]
                    if isinstance(body, dict) and body.get("private") and not prefix:
                        if not fresh:
                            atomic(target, {"excluded_private": True, "url": url, "retrieved_at": now()})
                        raise GitHubError("private repository excluded", retryable=False)
                    # Strip private commit identity details before persisting public API responses.
                    if parsed.path == "/user":
                        body = {k: body[k] for k in ("login", "id", "html_url", "type") if k in body}
                    body = public_data(body, preserve_bodies=self.preserve_bodies)
                    if not fresh and not content_response and (not isinstance(body, dict) or not body.get("incomplete_results")):
                        atomic(target, {"body": body, "next": following, "url": url, "retrieved_at": now()})
                    log("github_page", **({'private_source':True} if prefix else {'url':url}),requests=self.requests, remaining=remaining)
                    return body, following
            except urllib.error.HTTPError as exc:
                retryable = exc.code in (429, 500, 502, 503, 504) or (exc.code == 403 and (exc.headers.get("X-RateLimit-Remaining") == "0" or exc.headers.get("Retry-After")))
                wait = float(exc.headers.get("Retry-After", 2 ** attempt))
                if exc.headers.get("X-RateLimit-Remaining") == "0":
                    wait = max(wait, float(exc.headers.get("X-RateLimit-Reset", 0)) - time.time() + 1)
                if not retryable or attempt == self.config["max_retries"] or wait > self.config["max_wait_seconds"]:
                    context='private source' if prefix else parsed.path
                    raise GitHubError(f"GitHub HTTP {exc.code}: {context}", status=exc.code, retryable=retryable, retry_at=time.time()+max(0,min(wait,86400))) from None
                log("github_retry", status=exc.code, wait=wait)
                self.sleep(max(0, wait))
            except (urllib.error.URLError, TimeoutError):
                if attempt == self.config["max_retries"]:
                    raise GitHubError("GitHub network failure; retry later") from None
                self.sleep(min(2 ** attempt, self.config["max_wait_seconds"]))
        raise GitHubError("retry exhausted")

    def pages(self, path, params=None):
        params = {"per_page": 100, **(params or {})}
        while path:
            body, following = self.get(path, params)
            if not isinstance(body, list):
                raise GitHubError("expected paginated list")
            yield from body
            path, params = following, None

    def search(self, kind, query, since, until):
        """Split by second on 1000-result ceilings; reject indivisible/incomplete results."""
        from datetime import datetime, timedelta
        qualifier = "author-date" if kind == "commits" else "created"
        q = f"{query} {qualifier}:{since}..{until}"
        path = f"/search/{kind}"
        body, following = self.get(path, {"q": q, "per_page": 100})
        if body.get("incomplete_results") or body["total_count"] > 1000:
            start = datetime.fromisoformat(since.replace("Z", "+00:00"))
            end = datetime.fromisoformat(until.replace("Z", "+00:00"))
            if end <= start:
                raise GitHubError("search ceiling remains at one-second partition")
            middle = start + timedelta(seconds=int((end - start).total_seconds()) // 2)
            fmt = lambda d: d.isoformat(timespec="seconds").replace("+00:00", "Z")
            return self.search(kind, query, since, fmt(middle)) + self.search(kind, query, fmt(middle + timedelta(seconds=1)), until)
        result = body["items"]
        while following:
            body, following = self.get(following)
            if body.get("incomplete_results"):
                raise GitHubError("GitHub search returned incomplete_results")
            result.extend(body["items"])
        if len(result) != body.get("total_count", len(result)):
            raise GitHubError("search count changed during pagination")
        return result


def public_data(value, *, preserve_bodies=False):
    if isinstance(value, list):
        return [public_data(v, preserve_bodies=preserve_bodies) for v in value]
    if isinstance(value, dict):
        return {k: public_data(v, preserve_bodies=preserve_bodies) for k, v in value.items()
                if k not in ({"email", "verification", "text_matches"} | (set() if preserve_bodies else {"body"}))}
    return value
