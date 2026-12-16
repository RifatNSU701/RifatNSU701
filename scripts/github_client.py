import datetime
import json
import os
import urllib.error
import urllib.parse
import urllib.request

LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "C++": "#F34B7D",
    "C": "#555555",
    "Dart": "#00B4AB",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Shell": "#89E051",
    "SQL": "#E38C00",
    "PLSQL": "#DAD8D8",
    "PLpgSQL": "#336790",
    "Dockerfile": "#384D54",
    "Makefile": "#427819",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
    "Java": "#B07219",
    "Jupyter Notebook": "#DA5B0B",
    "Batchfile": "#C1F12E",
    "PowerShell": "#012456",
    "CMake": "#DA3434",
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    bio
    location
    websiteUrl
    followers { totalCount }
    repositories(
      first: 100
      ownerAffiliations: OWNER
      isFork: false
      privacy: PUBLIC
      orderBy: { field: PUSHED_AT, direction: DESC }
    ) {
      totalCount
      nodes {
        name
        description
        url
        homepageUrl
        stargazerCount
        forkCount
        pushedAt
        isArchived
        primaryLanguage { name color }
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges {
            size
            node { name color }
          }
        }
        repositoryTopics(first: 6) {
          nodes { topic { name } }
        }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository { name }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoriesWithContributedCommits
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
  }
}
"""


def _http_json(url, headers=None, payload=None, timeout=15):
    req_headers = {
        "User-Agent": "RifatNSU701-ProfileSync/2.0",
        "Accept": "application/vnd.github+json",
    }
    if headers:
        req_headers.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _aggregate_languages(lang_totals, lang_repo_counts=None):
    total_bytes = sum(lang_totals.values())
    if total_bytes <= 0:
        return []
    repo_counts = lang_repo_counts or {}
    ordered = sorted(lang_totals.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
    return [
        {
            "name": name,
            "bytes": size,
            "pct": round((size / total_bytes) * 100.0, 1),
            "repo_count": int(repo_counts.get(name, 1)),
            "color": LANGUAGE_COLORS.get(name, "#64748B"),
        }
        for name, size in ordered
    ]


def _compute_streaks(weeks):
    days = []
    for week in weeks or []:
        for day in week.get("contributionDays", []):
            days.append((day.get("date", ""), int(day.get("contributionCount") or 0)))
    days.sort(key=lambda item: item[0])
    if not days:
        return 0, 0

    longest = 0
    running = 0
    for _, count in days:
        if count > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    # Current streak checks up to today, allowing today to still be 0 if yesterday was active.
    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        idx -= 1

    return current, longest


def _normalize_repo_graphql(node):
    topics = [
        t["topic"]["name"]
        for t in (node.get("repositoryTopics", {}) or {}).get("nodes", [])
        if t and t.get("topic")
    ]
    primary_lang = (node.get("primaryLanguage") or {}).get("name") or ""
    return {
        "name": node["name"],
        "description": (node.get("description") or "").strip(),
        "url": node["url"],
        "homepage": (node.get("homepageUrl") or "").strip(),
        "stars": int(node.get("stargazerCount") or 0),
        "forks": int(node.get("forkCount") or 0),
        "pushed_at": node.get("pushedAt") or "",
        "archived": bool(node.get("isArchived")),
        "primary_language": primary_lang,
        "topics": topics,
    }


def _fetch_via_graphql(username, token, excluded):
    headers = {"Authorization": f"Bearer {token}"}
    body = _http_json(
        "https://api.github.com/graphql",
        headers=headers,
        payload={"query": GRAPHQL_QUERY, "variables": {"login": username}},
    )
    if body.get("errors") or not body.get("data", {}).get("user"):
        raise RuntimeError("GraphQL response missing user data")

    user = body["data"]["user"]
    repo_nodes = user["repositories"]["nodes"] or []
    pinned_names = {
        n["name"]
        for n in (user.get("pinnedItems", {}) or {}).get("nodes", [])
        if n and n.get("name")
    }

    repos = []
    lang_totals = {}
    lang_repo_counts = {}
    total_stars = 0

    for node in repo_nodes:
        name = node["name"]
        total_stars += int(node.get("stargazerCount") or 0)
        if name not in excluded:
            repos.append(_normalize_repo_graphql(node))
            seen_langs_in_repo = set()
            for edge in (node.get("languages", {}) or {}).get("edges", []):
                lang_name = edge["node"]["name"]
                lang_totals[lang_name] = lang_totals.get(lang_name, 0) + int(edge["size"])
                if lang_name not in seen_langs_in_repo and int(edge["size"]) > 0:
                    lang_repo_counts[lang_name] = lang_repo_counts.get(lang_name, 0) + 1
                    seen_langs_in_repo.add(lang_name)
                if edge["node"].get("color") and lang_name not in LANGUAGE_COLORS:
                    LANGUAGE_COLORS[lang_name] = edge["node"]["color"]

    contrib = user["contributionsCollection"]
    calendar = contrib["contributionCalendar"]
    weeks = calendar.get("weeks") or []
    recent_weeks = weeks[-26:]
    weekly_commits = [
        sum(int(d["contributionCount"]) for d in w.get("contributionDays", []))
        for w in recent_weeks
    ]
    current_streak, longest_streak = _compute_streaks(weeks)
    active_weeks = sum(1 for w in weekly_commits if w > 0)

    total_commits = int(contrib.get("totalCommitContributions") or 0) + int(
        contrib.get("restrictedContributionsCount") or 0
    )
    pull_requests = int(contrib.get("totalPullRequestContributions") or 0)
    issues_opened = int(contrib.get("totalIssueContributions") or 0)
    active_repos = int(
        contrib.get("totalRepositoriesWithContributedCommits") or len(repos)
    )

    return {
        "source": "graphql",
        "username": username,
        "public_repos": int(user["repositories"]["totalCount"]),
        "total_stars": total_stars,
        "contributions_1y": int(calendar["totalContributions"]),
        "contributions_label": "CONTRIBUTIONS (1Y)",
        "total_commits": total_commits or int(calendar["totalContributions"]),
        "pull_requests": pull_requests,
        "issues_opened": issues_opened,
        "active_repos": active_repos,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_weeks": active_weeks,
        "streak_available": True,
        "followers": int(user["followers"]["totalCount"]),
        "weekly_commits": weekly_commits or [0] * 26,
        "languages": _aggregate_languages(lang_totals, lang_repo_counts),
        "pinned_names": sorted(pinned_names),
        "repos": repos,
    }


def _compute_weekly_buckets(commit_dates, num_weeks=26):
    today = datetime.datetime.now(datetime.timezone.utc).date()
    current_monday = today - datetime.timedelta(days=today.weekday())
    start_monday = current_monday - datetime.timedelta(weeks=num_weeks - 1)
    buckets = [0] * num_weeks
    for dt_str in commit_dates:
        if not dt_str:
            continue
        try:
            d = datetime.date.fromisoformat(dt_str[:10])
        except ValueError:
            continue
        idx = (d - start_monday).days // 7
        if 0 <= idx < num_weeks:
            buckets[idx] += 1
    return buckets


def _fetch_via_rest(username, token, excluded):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    base = "https://api.github.com"

    user = _http_json(f"{base}/users/{urllib.parse.quote(username)}", headers=headers)
    raw_repos = _http_json(
        f"{base}/users/{urllib.parse.quote(username)}/repos?per_page=100&type=owner&sort=pushed",
        headers=headers,
    )

    non_fork_repos = [r for r in raw_repos if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count") or 0) for r in non_fork_repos)

    repos = []
    lang_totals = {}
    lang_repo_counts = {}
    active_for_lang = [r for r in non_fork_repos if r["name"] not in excluded][:14]

    for r in non_fork_repos:
        if r["name"] in excluded:
            continue
        repos.append(
            {
                "name": r["name"],
                "description": (r.get("description") or "").strip(),
                "url": r["html_url"],
                "homepage": (r.get("homepage") or "").strip(),
                "stars": int(r.get("stargazers_count") or 0),
                "forks": int(r.get("forks_count") or 0),
                "pushed_at": r.get("pushed_at") or "",
                "archived": bool(r.get("archived")),
                "primary_language": r.get("language") or "",
                "topics": r.get("topics") or [],
            }
        )

    for r in active_for_lang:
        try:
            langs = _http_json(
                f"{base}/repos/{urllib.parse.quote(username)}/{urllib.parse.quote(r['name'])}/languages",
                headers=headers,
            )
            for lang_name, size in langs.items():
                if int(size) > 0:
                    lang_totals[lang_name] = lang_totals.get(lang_name, 0) + int(size)
                    lang_repo_counts[lang_name] = lang_repo_counts.get(lang_name, 0) + 1
        except (urllib.error.URLError, urllib.error.HTTPError):
            continue

    since_dt = (
        datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(weeks=26)
    ).strftime("%Y-%m-%dT%H:%M:%SZ")
    seen_shas = set()
    commit_dates = []
    active_repo_set = set()

    for r in non_fork_repos[:10]:
        try:
            commits = _http_json(
                f"{base}/repos/{urllib.parse.quote(username)}/{urllib.parse.quote(r['name'])}/commits"
                f"?author={urllib.parse.quote(username)}&since={since_dt}&per_page=100",
                headers=headers,
            )
            if commits:
                active_repo_set.add(r["name"])
            for c in commits:
                sha = c.get("sha")
                if sha and sha not in seen_shas:
                    seen_shas.add(sha)
                    c_date = (
                        ((c.get("commit") or {}).get("author") or {}).get("date")
                        or ((c.get("commit") or {}).get("committer") or {}).get("date")
                    )
                    if c_date:
                        commit_dates.append(c_date)
        except (urllib.error.URLError, urllib.error.HTTPError):
            continue

    pull_requests = 0
    issues_opened = 0
    for q_type in ("pr", "issue"):
        try:
            res = _http_json(
                f"{base}/search/issues?q=author:{urllib.parse.quote(username)}+type:{q_type}",
                headers=headers,
            )
            if q_type == "pr":
                pull_requests = int(res.get("total_count") or 0)
            else:
                issues_opened = int(res.get("total_count") or 0)
        except (urllib.error.URLError, urllib.error.HTTPError):
            continue

    weekly_commits = _compute_weekly_buckets(commit_dates, 26)
    active_weeks = sum(1 for w in weekly_commits if w > 0)

    return {
        "source": "rest",
        "username": username,
        "public_repos": int(user.get("public_repos") or len(non_fork_repos)),
        "total_stars": total_stars,
        "contributions_1y": sum(weekly_commits),
        "contributions_label": "COMMITS (26W)",
        "total_commits": sum(weekly_commits),
        "pull_requests": pull_requests,
        "issues_opened": issues_opened,
        "active_repos": len(active_repo_set) or len(repos),
        "current_streak": 0,
        "longest_streak": 0,
        "active_weeks": active_weeks,
        "streak_available": False,
        "followers": int(user.get("followers") or 0),
        "weekly_commits": weekly_commits,
        "languages": _aggregate_languages(lang_totals, lang_repo_counts),
        "pinned_names": [],
        "repos": repos,
    }


def _fallback_data(profile):
    fb = profile.get("fallback_telemetry", {})
    raw_langs = fb.get("languages", [])
    total_bytes = sum(int(x.get("bytes") or 0) for x in raw_langs) or 1
    languages = [
        {
            "name": x["name"],
            "bytes": int(x.get("bytes") or 0),
            "pct": round((int(x.get("bytes") or 0) / total_bytes) * 100.0, 1),
            "repo_count": int(x.get("repo_count") or 1),
            "color": x.get("color") or LANGUAGE_COLORS.get(x["name"], "#64748B"),
        }
        for x in raw_langs[:6]
    ]
    repos = fb.get("repos") or [
        {
            "name": item["repo"],
            "description": item.get("architecture_scope", ""),
            "url": f"https://github.com/{profile['username']}/{item['repo']}",
            "homepage": item.get("demo_url", ""),
            "stars": 0,
            "forks": 0,
            "pushed_at": "",
            "archived": False,
            "primary_language": "",
            "topics": [],
        }
        for item in profile.get("featured_systems", [])
    ]
    weekly = fb.get("weekly_commits") or [0] * 18
    return {
        "source": "cached",
        "username": profile["username"],
        "public_repos": int(fb.get("public_repos") or len(repos)),
        "total_stars": int(fb.get("total_stars") or 0),
        "contributions_1y": int(fb.get("contributions_1y") or sum(weekly)),
        "contributions_label": fb.get("contributions_label") or "CONTRIBUTIONS (1Y)",
        "total_commits": int(fb.get("total_commits") or fb.get("contributions_1y") or sum(weekly)),
        "pull_requests": int(fb.get("pull_requests") or 0),
        "issues_opened": int(fb.get("issues_opened") or 0),
        "active_repos": int(fb.get("active_repos") or len(repos)),
        "current_streak": int(fb.get("current_streak") or 0),
        "longest_streak": int(fb.get("longest_streak") or 0),
        "active_weeks": int(fb.get("active_weeks") or sum(1 for w in weekly if w > 0)),
        "streak_available": bool(fb.get("longest_streak")),
        "followers": int(fb.get("followers") or 0),
        "weekly_commits": weekly,
        "languages": languages,
        "pinned_names": [item["repo"] for item in profile.get("featured_systems", [])],
        "repos": repos,
    }


def fetch_github_telemetry(profile):
    username = profile["username"]
    excluded = set(profile.get("excluded_repos") or [username])
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""

    if token:
        try:
            return _fetch_via_graphql(username, token, excluded)
        except Exception:
            pass

    try:
        return _fetch_via_rest(username, token, excluded)
    except Exception:
        return _fallback_data(profile)
