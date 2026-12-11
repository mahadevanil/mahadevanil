"""GitHub API access: GraphQL for profile data, REST for notebook files.

Standard library only. Every request retries with exponential backoff on
network errors and 5xx responses, and waits out rate limits using GitHub's
retry-after / x-ratelimit-reset headers.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable

from . import metrics

API = "https://api.github.com"
MAX_WAIT = 15 * 60          # give up rather than sleep longer than this
MAX_NOTEBOOK = 50_000_000   # skip notebooks bigger than 50 MB
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


class GitHubError(RuntimeError):
    pass


class NotFound(GitHubError):
    pass


def wait_seconds(status: int, headers: dict, attempt: int, now: float) -> float | None:
    """How long to wait before retrying a failed request, or None to give up.

    403/429 count as rate limiting only when GitHub says so in the headers;
    any other 403 is a real permission error.
    """
    h = {k.lower(): v for k, v in headers.items()}
    if status in (403, 429):
        if "retry-after" in h:
            return float(h["retry-after"])
        if h.get("x-ratelimit-remaining") == "0" and "x-ratelimit-reset" in h:
            return max(float(h["x-ratelimit-reset"]) - now, 0) + 1
        return 60.0 * (attempt + 1) if status == 429 else None
    if status >= 500:
        return float(2 ** attempt)
    return None


class Client:
    def __init__(self, token: str, tries: int = 6, sleep: Callable[[float], None] = time.sleep):
        self.token = token
        self.tries = tries
        self.sleep = sleep

    def _request(self, url: str, body: dict | None = None,
                 accept: str = "application/vnd.github+json") -> bytes:
        data = json.dumps(body).encode() if body is not None else None
        for attempt in range(self.tries):
            req = urllib.request.Request(url, data=data, headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": accept,
                "User-Agent": "profile-readme-builder",
                "X-GitHub-Api-Version": "2022-11-28",
            })
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    return resp.read()
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    raise NotFound(url) from None
                wait = wait_seconds(e.code, dict(e.headers), attempt, time.time())
                if wait is None or wait > MAX_WAIT:
                    raise GitHubError(f"HTTP {e.code} for {url}") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                wait = float(2 ** attempt)
            if attempt < self.tries - 1:
                print(f"  retrying in {wait:.0f}s", file=sys.stderr)
                self.sleep(wait)
        raise GitHubError(f"gave up after {self.tries} tries: {url}")

    def graphql(self, query: str, variables: dict | None = None,
                allow_not_found: bool = False) -> dict:
        for attempt in range(self.tries):
            out = json.loads(self._request(f"{API}/graphql", {"query": query,
                                                              "variables": variables or {}}))
            errors = out.get("errors") or []
            if any(e.get("type") == "RATE_LIMITED" for e in errors) and attempt < self.tries - 1:
                self.sleep(float(2 ** (attempt + 2)))
                continue
            real = [e for e in errors if not (allow_not_found and e.get("type") == "NOT_FOUND")]
            if real:
                raise GitHubError("; ".join(e.get("message", "?") for e in real))
            return out["data"]
        raise GitHubError("GraphQL rate limited")

    def rest(self, path: str, raw: bool = False) -> bytes:
        accept = "application/vnd.github.raw+json" if raw else "application/vnd.github+json"
        return self._request(f"{API}{path}", accept=accept)


USER_QUERY = """
query($login: String!, $mergedQuery: String!) {
  user(login: $login) {
    name
    createdAt
    followers { totalCount }
    publicRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    contributionsCollection {
      contributionYears
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
  merged: search(query: $mergedQuery, type: ISSUE) { issueCount }
}
"""

REPOS_QUERY = """
query($login: String!, $after: String, $privacy: RepositoryPrivacy) {
  user(login: $login) {
    repositories(first: 50, after: $after, ownerAffiliations: OWNER, isFork: false,
                 privacy: $privacy, orderBy: {field: NAME, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        name isPrivate stargazerCount
        defaultBranchRef { name }
        languages(first: 30, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def fetch(client: Client, login: str, projects: list[dict], include_private: bool,
          sees_private: bool, notebook_cache: dict) -> dict:
    """Everything the images need, as plain JSON-ready data."""
    print("  profile and calendar")
    u = client.graphql(USER_QUERY, {"login": login,
                                    "mergedQuery": f"author:{login} is:pr is:merged"})
    user = u["user"]
    if user is None:
        raise GitHubError(f"no such user: {login}")
    cc = user["contributionsCollection"]
    calendar = [[d["date"], d["contributionCount"], LEVELS.get(d["contributionLevel"], 0)]
                for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]

    print("  commit totals per year")
    years = sorted(cc["contributionYears"])
    parts = [f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", '
             f'to: "{y}-12-31T23:59:59Z") {{ totalCommitContributions }}' for y in years]
    yq = client.graphql(f"query($login: String!) {{ user(login: $login) {{ {' '.join(parts)} }} }}",
                        {"login": login})["user"]
    commits = sum(yq[f"y{y}"]["totalCommitContributions"] for y in years)

    print("  repositories")
    repos = []
    privacy = None if include_private else "PUBLIC"
    after = None
    while True:
        page = client.graphql(REPOS_QUERY, {"login": login, "after": after,
                                            "privacy": privacy})["user"]["repositories"]
        for n in page["nodes"]:
            repos.append({
                "name": n["name"],
                "private": n["isPrivate"],
                "stars": n["stargazerCount"],
                "branch": (n["defaultBranchRef"] or {}).get("name"),
                "languages": {e["node"]["name"]: e["size"] for e in n["languages"]["edges"]},
                "notebooks": [],
            })
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]

    total_repos = None
    if sees_private:  # a personal token sees its owner's private repos via viewer
        v = client.graphql("{ viewer { login repositories(ownerAffiliations: OWNER) "
                           "{ totalCount } } }")["viewer"]
        if v["login"].lower() == login.lower():
            total_repos = v["repositories"]["totalCount"]

    notebooks = fetch_notebooks(client, login, repos, notebook_cache)

    print("  projects")
    cards = {}
    if projects:
        decls, fields, variables = [], [], {}
        for i, p in enumerate(projects):
            owner, _, name = p["repo"].rpartition("/")
            variables[f"o{i}"], variables[f"n{i}"] = owner or login, name
            decls.append(f"$o{i}: String!, $n{i}: String!")
            fields.append(f"p{i}: repository(owner: $o{i}, name: $n{i}) "
                          "{ name url stargazerCount isPrivate primaryLanguage { name } }")
        pq = client.graphql(f"query({', '.join(decls)}) {{ {' '.join(fields)} }}",
                            variables, allow_not_found=True)
        for i, p in enumerate(projects):
            r = pq.get(f"p{i}")
            cards[p["repo"]] = None if r is None or r["isPrivate"] else {
                "url": r["url"], "stars": r["stargazerCount"],
                "language": (r["primaryLanguage"] or {}).get("name"),
            }

    return {
        "login": login,
        "name": user["name"],
        "created_at": user.get("createdAt"),
        "followers": user["followers"]["totalCount"],
        "public_repos": user["publicRepos"]["totalCount"],
        "total_repos": total_repos,
        "calendar": calendar,
        "last_year_total": cc["contributionCalendar"]["totalContributions"],
        "commits_all_time": commits,
        "merged_prs": u["merged"]["issueCount"],
        "repos": repos,
        "projects": cards,
        "notebooks": notebooks,
    }


def fetch_notebooks(client: Client, login: str, repos: list[dict], cache: dict) -> dict:
    """Code-cell size of every notebook in public repos, keyed by blob sha.

    Blob shas change only when a file changes, so cached entries are reused
    and only new or edited notebooks are downloaded.
    """
    out = {}
    for repo in repos:
        if repo["private"] or metrics.NOTEBOOK not in repo["languages"] or not repo["branch"]:
            continue
        print(f"  notebooks in {repo['name']}")
        branch = urllib.parse.quote(repo["branch"], safe="")
        try:
            tree = json.loads(client.rest(f"/repos/{login}/{repo['name']}/git/trees/{branch}?recursive=1"))
        except NotFound:
            continue
        for entry in tree.get("tree", []):
            if entry["type"] != "blob" or not entry["path"].lower().endswith(".ipynb"):
                continue
            sha = entry["sha"]
            repo["notebooks"].append(sha)
            if sha in cache:
                out[sha] = cache[sha]
                continue
            if entry.get("size", 0) > MAX_NOTEBOOK:
                out[sha] = {"language": "Python", "code_bytes": 0}
                continue
            raw = client.rest(f"/repos/{login}/{repo['name']}/git/blobs/{sha}", raw=True)
            lang, size = metrics.notebook_code(raw)
            out[sha] = {"language": lang, "code_bytes": size}
    return out
