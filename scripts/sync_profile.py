import hashlib
import json
from pathlib import Path

from github_client import fetch_github_telemetry
from svg_engine import (
    render_credential_ledger,
    render_graph_placeholder,
    render_hero_sdn,
    render_secops_pipeline,
    render_security_arsenal,
    render_systems_bus,
    render_telemetry_console,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
GEN_DIR = ROOT / "assets" / "generated"
CONTRIB_DIR = ROOT / "profile-3d-contrib"
CACHE_DIR = ROOT / ".cache"
README_PATH = ROOT / "README.md"


def _load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _clean_md_cell(text):
    return " ".join(str(text or "").replace("|", "/").split())


def _build_project_rows(profile, telemetry):
    username = profile["username"]
    max_rows = int(profile.get("max_projects_in_table") or 6)
    excluded = set(profile.get("excluded_repos") or [username])
    live_by_name = {r["name"].lower(): r for r in telemetry.get("repos", []) if r.get("name")}

    rows = []
    seen = set()

    for feat in profile.get("featured_systems", []):
        repo_key = feat["repo"].lower()
        if feat["repo"] in excluded:
            continue
        live = live_by_name.get(repo_key, {})
        repo_url = live.get("url") or f"https://github.com/{username}/{feat['repo']}"
        demo_url = (feat.get("demo_url") or live.get("homepage") or "").strip()
        scope = feat.get("architecture_scope") or live.get("description") or "Production repository"
        stack = feat.get("stack") or live.get("primary_language") or "Engineering"
        stars = int(live.get("stars") or 0)
        pushed = (live.get("pushed_at") or "")[:10] or "—"
        rows.append(
            {
                "repo": feat["repo"],
                "display_name": feat.get("display_name") or feat["repo"],
                "url": repo_url,
                "demo_url": demo_url,
                "scope": scope,
                "stack": stack,
                "stars": stars,
                "pushed": pushed,
                "primary_language": live.get("primary_language") or "",
            }
        )
        seen.add(repo_key)

    remaining = [
        r for r in telemetry.get("repos", [])
        if r.get("name") and r["name"].lower() not in seen and r["name"] not in excluded and not r.get("archived")
    ]
    remaining.sort(key=lambda r: (-int(r.get("stars") or 0), r.get("pushed_at") or ""))

    for r in remaining:
        if len(rows) >= max_rows:
            break
        topics = r.get("topics") or []
        lang = r.get("primary_language") or "Systems"
        stack = " · ".join([lang] + topics[:2]) if topics else lang
        rows.append(
            {
                "repo": r["name"],
                "display_name": r["name"],
                "url": r["url"],
                "demo_url": (r.get("homepage") or "").strip(),
                "scope": r.get("description") or "Active public engineering repository",
                "stack": stack,
                "stars": int(r.get("stars") or 0),
                "pushed": (r.get("pushed_at") or "")[:10] or "—",
                "primary_language": lang,
            }
        )
        seen.add(r["name"].lower())

    return rows[:max_rows]


def _render_projects_markdown(rows):
    if not rows:
        return "_No active public systems indexed yet._"
    lines = [
        "| System | Architecture & Scope | Stack | Stars | Last Push |",
        "| :--- | :--- | :--- | :---: | :---: |",
    ]
    for r in rows:
        name_link = f"[**{_clean_md_cell(r['display_name'])}**]({r['url']})"
        if r["demo_url"]:
            name_link += f" &middot; [Live]({r['demo_url']})"
        lines.append(
            f"| {name_link} | {_clean_md_cell(r['scope'])} | "
            f"`{_clean_md_cell(r['stack'])}` | {r['stars']} | `{r['pushed']}` |"
        )
    return "\n".join(lines)


def _render_certs_markdown(certifications):
    if not certifications:
        return "_No credentials indexed in `data/certifications.json`._"
    blocks = []
    for idx, cert in enumerate(certifications, start=1):
        title = _clean_md_cell(cert.get("title", "Credential"))
        issuer = _clean_md_cell(cert.get("issuer", "Issuer"))
        issued = _clean_md_cell(cert.get("issued", "—"))
        cred_id = _clean_md_cell(cert.get("credential_id", "—"))
        domain = _clean_md_cell(cert.get("domain", "—"))
        verify_url = (cert.get("verify_url") or "").strip()
        verify_cell = f"[Verify Credential]({verify_url})" if verify_url else "—"
        img_rel = (cert.get("image") or "").strip()
        img_block = ""
        if img_rel and (ROOT / img_rel).is_file():
            img_block = f'\n<p><img src="{img_rel}" alt="{title}" width="520" /></p>\n'

        blocks.append(
            f"**{idx:02d} &middot; {title}** — *{issuer}* (`{issued}`)\n\n"
            f"<details>\n"
            f"<summary>Inspect Credential &amp; Verification Details</summary>\n\n"
            f"| Field | Value |\n"
            f"| :--- | :--- |\n"
            f"| **Issuer** | {issuer} |\n"
            f"| **Credential ID** | `{cred_id}` |\n"
            f"| **Domain Focus** | {domain} |\n"
            f"| **Issued** | `{issued}` |\n"
            f"| **Verification** | {verify_cell} |\n"
            f"{img_block}\n"
            f"</details>"
        )
    return "\n\n".join(blocks)


def _replace_sync_block(content, marker, replacement):
    start_tag = f"<!-- SYNC:{marker}:START -->"
    end_tag = f"<!-- SYNC:{marker}:END -->"
    start_idx = content.index(start_tag)
    end_idx = content.index(end_tag)
    if end_idx < start_idx:
        raise ValueError(f"Invalid SYNC marker order for {marker}")
    return (
        content[: start_idx + len(start_tag)]
        + "\n"
        + replacement
        + "\n"
        + content[end_idx:]
    )


def _compute_state_hash(profile, certs_doc, telemetry, project_rows):
    code_sources = []
    for name in ("github_client.py", "svg_engine.py", "sync_profile.py"):
        code_sources.append((ROOT / "scripts" / name).read_text(encoding="utf-8"))
    payload = {
        "profile": profile,
        "certs": certs_doc,
        "telemetry": telemetry,
        "project_rows": project_rows,
        "code": code_sources,
    }
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _expected_outputs_exist():
    names = [
        "hero-sdn-light.svg",
        "hero-sdn-dark.svg",
        "secops-pipeline-light.svg",
        "secops-pipeline-dark.svg",
        "security-arsenal-light.svg",
        "security-arsenal-dark.svg",
        "systems-bus-light.svg",
        "systems-bus-dark.svg",
        "credential-ledger-light.svg",
        "credential-ledger-dark.svg",
        "telemetry-console-light.svg",
        "telemetry-console-dark.svg",
        "snake-light.svg",
        "snake-dark.svg",
    ]
    contrib = [
        "profile-night-view.svg",
        "profile-green-animate.svg",
        "profile-night-rainbow.svg",
        "profile-night-green.svg",
        "profile-gitblock.svg",
    ]
    return (
        README_PATH.is_file()
        and all((GEN_DIR / n).is_file() for n in names)
        and all((CONTRIB_DIR / n).is_file() for n in contrib)
    )


def _write_if_changed(path, content):
    if path.is_file() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return True


def _ensure_graph_placeholders():
    GEN_DIR.mkdir(parents=True, exist_ok=True)
    CONTRIB_DIR.mkdir(parents=True, exist_ok=True)

    placeholders = [
        (GEN_DIR / "snake-light.svg", "light", "AUTONOMOUS CONTRIBUTION ROUTING GRID", "AWAITING SYNC-GRAPHS WORKFLOW", 160),
        (GEN_DIR / "snake-dark.svg", "dark", "AUTONOMOUS CONTRIBUTION ROUTING GRID", "AWAITING SYNC-GRAPHS WORKFLOW", 160),
        (CONTRIB_DIR / "profile-night-view.svg", "dark", "3D CONTRIBUTION TELEMETRY // NIGHT VIEW", "AWAITING SYNC-GRAPHS WORKFLOW", 220),
        (CONTRIB_DIR / "profile-green-animate.svg", "light", "3D CONTRIBUTION TELEMETRY // LIGHT VIEW", "AWAITING SYNC-GRAPHS WORKFLOW", 220),
        (CONTRIB_DIR / "profile-night-rainbow.svg", "dark", "3D CONTRIBUTION TELEMETRY // NIGHT RAINBOW", "AWAITING SYNC-GRAPHS WORKFLOW", 220),
        (CONTRIB_DIR / "profile-night-green.svg", "dark", "3D CONTRIBUTION TELEMETRY // MATRIX GREEN", "AWAITING SYNC-GRAPHS WORKFLOW", 220),
        (CONTRIB_DIR / "profile-gitblock.svg", "dark", "3D CONTRIBUTION TELEMETRY // GITBLOCK", "AWAITING SYNC-GRAPHS WORKFLOW", 220),
    ]
    for path, theme, title, subtitle, height in placeholders:
        if not path.is_file():
            path.write_text(
                render_graph_placeholder(theme, title, subtitle, height=height),
                encoding="utf-8",
                newline="\n",
            )


def main():
    profile = _load_json(DATA_DIR / "profile.json")
    certs_doc = _load_json(DATA_DIR / "certifications.json")
    certifications = certs_doc.get("certifications") or []

    telemetry = fetch_github_telemetry(profile)
    if not telemetry.get("languages"):
        fb_langs = (profile.get("fallback_telemetry") or {}).get("languages") or []
        total = sum(int(x.get("bytes") or 0) for x in fb_langs) or 1
        telemetry["languages"] = [
            {
                "name": x["name"],
                "bytes": int(x.get("bytes") or 0),
                "pct": round((int(x.get("bytes") or 0) / total) * 100.0, 1),
                "color": x.get("color") or "#64748B",
            }
            for x in fb_langs[:6]
        ]

    project_rows = _build_project_rows(profile, telemetry)
    state_hash = _compute_state_hash(profile, certs_doc, telemetry, project_rows)

    hash_file = CACHE_DIR / "state_hash.json"
    if hash_file.is_file() and _expected_outputs_exist():
        try:
            cached = json.loads(hash_file.read_text(encoding="utf-8"))
            if cached.get("hash") == state_hash:
                print(f"State unchanged ({state_hash[:12]}); skipping file writes.")
                return
        except (ValueError, OSError):
            pass

    _ensure_graph_placeholders()

    for theme in ("light", "dark"):
        _write_if_changed(GEN_DIR / f"hero-sdn-{theme}.svg", render_hero_sdn(theme, profile, telemetry))
        _write_if_changed(GEN_DIR / f"secops-pipeline-{theme}.svg", render_secops_pipeline(theme))
        _write_if_changed(GEN_DIR / f"security-arsenal-{theme}.svg", render_security_arsenal(theme, profile))
        _write_if_changed(GEN_DIR / f"systems-bus-{theme}.svg", render_systems_bus(theme, project_rows))
        _write_if_changed(GEN_DIR / f"credential-ledger-{theme}.svg", render_credential_ledger(theme, len(certifications)))
        _write_if_changed(GEN_DIR / f"telemetry-console-{theme}.svg", render_telemetry_console(theme, telemetry))

    readme_text = README_PATH.read_text(encoding="utf-8")
    readme_text = _replace_sync_block(readme_text, "PROJECTS", _render_projects_markdown(project_rows))
    readme_text = _replace_sync_block(readme_text, "CERTS", _render_certs_markdown(certifications))
    _write_if_changed(README_PATH, readme_text)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    hash_file.write_text(
        json.dumps({"hash": state_hash, "source": telemetry.get("source")}, indent=2),
        encoding="utf-8",
        newline="\n",
    )
    print(f"Synced profile via {telemetry.get('source')} ({state_hash[:12]}).")


if __name__ == "__main__":
    main()
