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
    "Swift": "#F05138",
    "Kotlin": "#A97BFF",
    "Objective-C": "#438EFF",
    "Tcl": "#E4CC98",
}

MONTH_ABBR = ("", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
WEEKDAY_NAMES = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")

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
        "User-Agent": "RifatNSU701-ProfileSync/1.0",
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


def _aggregate_languages(lang_totals, lang_repo_counts=None, limit=7):
    total_bytes = sum(lang_totals.values())
    if total_bytes <= 0:
        return [], 0, 0
    counts = lang_repo_counts or {}
    ordered = sorted(lang_totals.items(), key=lambda kv: (-kv[1], kv[0]))
    top = [
        {
            "name": name,
            "bytes": size,
            "pct": round((size / total_bytes) * 100.0, 1),
            "repo_count": int(counts.get(name, 1)),
            "color": LANGUAGE_COLORS.get(name, "#64748B"),
        }
        for name, size in ordered[:limit]
    ]
    return top, len(lang_totals), total_bytes


def _top_starred_repos(repos, limit=5):
    candidates = [r for r in repos if not r.get("archived")]
    candidates.sort(
        key=lambda r: (int(r.get("stars") or 0), int(r.get("forks") or 0), r.get("pushed_at") or ""),
        reverse=True,
    )
    out = []
    for r in candidates[:limit]:
        lang = r.get("primary_language") or "Systems"
        out.append(
            {
                "name": r["name"],
                "stars": int(r.get("stars") or 0),
                "forks": int(r.get("forks") or 0),
                "primary_language": lang,
                "color": LANGUAGE_COLORS.get(lang, "#2DD4BF"),
                "url": r.get("url") or "",
            }
        )
    return out


def _normalize_repo_graphql(node):
    topics = [
        t["topic"]["name"]
        for t in (node.get("repositoryTopics", {}) or {}).get("nodes", [])
        if t and t.get("topic")
    ]
    primary_node = node.get("primaryLanguage") or {}
    primary_lang = primary_node.get("name") or ""
    if primary_lang and primary_node.get("color") and primary_lang not in LANGUAGE_COLORS:
        LANGUAGE_COLORS[primary_lang] = primary_node["color"]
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


def _analyze_calendar_days(weeks):
    days = []
    for week in weeks or []:
        for day in week.get("contributionDays") or []:
            dt_str = (day.get("date") or "")[:10]
            if not dt_str:
                continue
            try:
                dt = datetime.date.fromisoformat(dt_str)
            except ValueError:
                continue
            days.append((dt, dt_str, int(day.get("contributionCount") or 0)))

    days.sort(key=lambda item: item[0])
    if not days:
        today = datetime.datetime.now(datetime.timezone.utc).date()
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "busiest_day": {"date": today.isoformat(), "count": 0},
            "monthly_contributions": [{"key": f"{today.year}-{m:02d}", "label": MONTH_ABBR[m], "count": 0} for m in range(1, 13)],
            "weekday_distribution": [{"day": d, "count": 0} for d in WEEKDAY_NAMES],
        }

    longest_streak = 0
    running = 0
    for _, _, cnt in days:
        if cnt > 0:
            running += 1
            if running > longest_streak:
                longest_streak = running
        else:
            running = 0

    idx_end = len(days) - 1
    if days[idx_end][2] == 0 and idx_end > 0 and days[idx_end - 1][2] > 0:
        idx_end -= 1
    current_streak = 0
    for idx in range(idx_end, -1, -1):
        if days[idx][2] > 0:
            current_streak += 1
        else:
            break

    busiest_dt, busiest_str, busiest_cnt = max(days, key=lambda item: (item[2], item[0]))

    month_totals = {}
    weekday_totals = [0] * 7
    for dt, dt_str, cnt in days:
        ym = dt_str[:7]
        month_totals[ym] = month_totals.get(ym, 0) + cnt
        weekday_totals[(dt.weekday() + 1) % 7] += cnt

    end_dt = days[-1][0]
    monthly = []
    for offset in range(11, -1, -1):
        total_months = end_dt.year * 12 + (end_dt.month - 1) - offset
        yr = total_months // 12
        mo = (total_months % 12) + 1
        key = f"{yr:04d}-{mo:02d}"
        monthly.append({"key": key, "label": MONTH_ABBR[mo], "count": month_totals.get(key, 0)})

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "busiest_day": {"date": busiest_str, "count": busiest_cnt},
        "monthly_contributions": monthly,
        "weekday_distribution": [{"day": WEEKDAY_NAMES[i], "count": weekday_totals[i]} for i in range(7)],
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
    total_forks = 0

    for node in repo_nodes:
        name = node["name"]
        total_stars += int(node.get("stargazerCount") or 0)
        total_forks += int(node.get("forkCount") or 0)
        if name not in excluded:
            repos.append(_normalize_repo_graphql(node))
            seen_repo_langs = set()
            for edge in (node.get("languages", {}) or {}).get("edges", []):
                lang_name = edge["node"]["name"]
                lang_totals[lang_name] = lang_totals.get(lang_name, 0) + int(edge["size"])
                seen_repo_langs.add(lang_name)
                if edge["node"].get("color") and lang_name not in LANGUAGE_COLORS:
                    LANGUAGE_COLORS[lang_name] = edge["node"]["color"]
            for lang_name in seen_repo_langs:
                lang_repo_counts[lang_name] = lang_repo_counts.get(lang_name, 0) + 1

    cc = user["contributionsCollection"]
    calendar = cc["contributionCalendar"]
    weeks = calendar.get("weeks") or []
    weekly_commits = [
        sum(int(d["contributionCount"]) for d in w.get("contributionDays", []))
        for w in weeks[-18:]
    ]
    cal_stats = _analyze_calendar_days(weeks)
    top_langs, total_langs, total_code_bytes = _aggregate_languages(lang_totals, lang_repo_counts, limit=7)

    activity_breakdown = {
        "commits": int(cc.get("totalCommitContributions") or 0) + int(cc.get("restrictedContributionsCount") or 0),
        "prs": int(cc.get("totalPullRequestContributions") or 0),
        "issues": int(cc.get("totalIssueContributions") or 0),
        "reviews": int(cc.get("totalPullRequestReviewContributions") or 0),
    }

    return {
        "source": "graphql",
        "username": username,
        "public_repos": int(user["repositories"]["totalCount"]),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "contributions_1y": int(calendar["totalContributions"]),
        "contributions_label": "CONTRIBUTIONS (1Y)",
        "current_streak": cal_stats["current_streak"],
        "longest_streak": cal_stats["longest_streak"],
        "busiest_day": cal_stats["busiest_day"],
        "followers": int(user["followers"]["totalCount"]),
        "weekly_commits": weekly_commits or [0] * 18,
        "monthly_contributions": cal_stats["monthly_contributions"],
        "weekday_distribution": cal_stats["weekday_distribution"],
        "activity_breakdown": activity_breakdown,
        "languages": top_langs,
        "total_languages": total_langs,
        "total_code_bytes": total_code_bytes,
        "top_starred_repos": _top_starred_repos(repos, limit=5),
        "pinned_names": sorted(pinned_names),
        "repos": repos,
    }


def _fetch_via_rest(username, token, excluded, profile):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    base = "https://api.github.com"

    user = _http_json(f"{base}/users/{urllib.parse.quote(username)}", headers=headers)
    raw_repos = _http_json(
        f"{base}/users/{urllib.parse.quote(username)}/repos?per_page=100&type=owner&sort=pushed",
        headers=headers,
    )

    non_fork_repos = [r for r in raw_repos if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count") or 0) for r in non_fork_repos)
    total_forks = sum(int(r.get("forks_count") or 0) for r in non_fork_repos)

    repos = []
    lang_totals = {}
    lang_repo_counts = {}
    active_for_lang = [r for r in non_fork_repos if r["name"] not in excluded][:20]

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
                lang_totals[lang_name] = lang_totals.get(lang_name, 0) + int(size)
                lang_repo_counts[lang_name] = lang_repo_counts.get(lang_name, 0) + 1
        except (urllib.error.URLError, urllib.error.HTTPError):
            continue

    recent_day_counts = {}
    recent_commits = 0
    recent_prs = 0
    recent_issues = 0
    recent_reviews = 0
    try:
        events = _http_json(
            f"{base}/users/{urllib.parse.quote(username)}/events/public?per_page=100",
            headers=headers,
        )
        for ev in events or []:
            etype = ev.get("type") or ""
            created = (ev.get("created_at") or "")[:10]
            payload = ev.get("payload") or {}
            weight = 0
            if etype == "PushEvent":
                weight = max(1, int(payload.get("size") or len(payload.get("commits") or []) or 1))
                recent_commits += weight
            elif etype == "PullRequestEvent":
                weight = 1
                recent_prs += 1
            elif etype == "IssuesEvent":
                weight = 1
                recent_issues += 1
            elif etype == "PullRequestReviewEvent":
                weight = 1
                recent_reviews += 1
            elif etype in {"CreateEvent", "ReleaseEvent"}:
                weight = 1
                recent_commits += 1
            if weight and created:
                recent_day_counts[created] = recent_day_counts.get(created, 0) + weight
    except (urllib.error.URLError, urllib.error.HTTPError):
        pass

    fb = profile.get("fallback_telemetry") or {}
    monthly = list(fb.get("monthly_contributions") or [])
    weekday = list(fb.get("weekday_distribution") or [])
    activity = dict(fb.get("activity_breakdown") or {"commits": 232, "prs": 8, "issues": 2, "reviews": 6})
    top_langs, total_langs, total_code_bytes = _aggregate_languages(lang_totals, lang_repo_counts, limit=7)

    if not top_langs:
        fb_langs = fb.get("languages") or []
        total_b = sum(int(x.get("bytes") or 0) for x in fb_langs) or 1
        top_langs = [
            {
                "name": x["name"],
                "bytes": int(x.get("bytes") or 0),
                "pct": round((int(x.get("bytes") or 0) / total_b) * 100.0, 1),
                "repo_count": int(x.get("repo_count") or 1),
                "color": x.get("color") or LANGUAGE_COLORS.get(x["name"], "#64748B"),
            }
            for x in fb_langs[:7]
        ]
        total_langs = int(fb.get("total_languages") or len(fb_langs))
        total_code_bytes = total_b

    recent_total = recent_commits + recent_prs + recent_issues + recent_reviews
    contributions_1y = max(int(fb.get("contributions_1y") or 0), recent_total)

    return {
        "source": "rest",
        "username": username,
        "public_repos": int(user.get("public_repos") or len(non_fork_repos)),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "contributions_1y": contributions_1y,
        "contributions_label": fb.get("contributions_label") or "CONTRIBUTIONS (1Y)",
        "current_streak": int(fb.get("current_streak") or 0),
        "longest_streak": int(fb.get("longest_streak") or 0),
        "busiest_day": fb.get("busiest_day") or {"date": "—", "count": 0},
        "followers": int(user.get("followers") or 0),
        "weekly_commits": fb.get("weekly_commits") or [0] * 18,
        "monthly_contributions": monthly,
        "weekday_distribution": weekday,
        "activity_breakdown": activity,
        "languages": top_langs,
        "total_languages": total_langs,
        "total_code_bytes": total_code_bytes,
        "top_starred_repos": _top_starred_repos(repos, limit=5),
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
        for x in raw_langs[:7]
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
    return {
        "source": "fallback",
        "username": profile["username"],
        "public_repos": int(fb.get("public_repos") or len(repos)),
        "total_stars": int(fb.get("total_stars") or 0),
        "total_forks": int(fb.get("total_forks") or sum(int(r.get("forks") or 0) for r in repos)),
        "contributions_1y": int(fb.get("contributions_1y") or 0),
        "contributions_label": fb.get("contributions_label") or "CONTRIBUTIONS (1Y)",
        "current_streak": int(fb.get("current_streak") or 0),
        "longest_streak": int(fb.get("longest_streak") or 0),
        "busiest_day": fb.get("busiest_day") or {"date": "—", "count": 0},
        "followers": int(fb.get("followers") or 0),
        "weekly_commits": fb.get("weekly_commits") or [0] * 18,
        "monthly_contributions": fb.get("monthly_contributions") or [],
        "weekday_distribution": fb.get("weekday_distribution") or [{"day": d, "count": 0} for d in WEEKDAY_NAMES],
        "activity_breakdown": fb.get("activity_breakdown") or {"commits": 0, "prs": 0, "issues": 0, "reviews": 0},
        "languages": languages,
        "total_languages": int(fb.get("total_languages") or len(languages)),
        "total_code_bytes": total_bytes,
        "top_starred_repos": _top_starred_repos(repos, limit=5),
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
        return _fetch_via_rest(username, token, excluded, profile)
    except Exception:
        return _fallback_data(profile)
