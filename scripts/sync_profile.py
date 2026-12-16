import hashlib
import json
import urllib.parse
from pathlib import Path

from github_client import fetch_github_telemetry
from svg_engine import (
    render_about_dossier,
    render_cert_cards,
    render_cta_portfolio,
    render_fullstack_matrix,
    render_graph_placeholder,
    render_hero_sdn,
    render_projects_grid,
    render_secops_pipeline,
    render_security_arsenal,
    render_telemetry_console,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
GEN_DIR = ROOT / "assets" / "generated"
CONTRIB_DIR = ROOT / "profile-3d-contrib"
CACHE_DIR = ROOT / ".cache"
README_PATH = ROOT / "README.md"

OBSOLETE_SVGS = (
    "systems-bus-light.svg",
    "systems-bus-dark.svg",
    "credential-ledger-light.svg",
    "credential-ledger-dark.svg",
)


def _load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _clean_md_cell(text):
    return " ".join(str(text or "").replace("|", "/").split())


def _badge_quote(text):
    return urllib.parse.quote(str(text or "").replace("-", "--").replace("_", "__"), safe="")


def _build_project_rows(profile, telemetry):
    username = profile["username"]
    max_rows = int(profile.get("max_projects_in_table") or 6)
    excluded = {x.lower() for x in (profile.get("excluded_repos") or [username])}
    live_by_name = {r["name"].lower(): r for r in telemetry.get("repos", []) if r.get("name")}

    rows = []
    seen = set()

    for feat in profile.get("featured_systems", []):
        candidates = [feat["repo"]] + list(feat.get("aliases") or [])
        if any(c.lower() in excluded for c in candidates):
            continue

        live = {}
        matched_name = feat["repo"]
        for cand in candidates:
            hit = live_by_name.get(cand.lower())
            if hit:
                live = hit
                matched_name = hit["name"]
                break

        repo_url = live.get("url") or f"https://github.com/{username}/{matched_name}"
        demo_url = (live.get("homepage") or feat.get("demo_url") or "").strip()
        scope = feat.get("architecture_scope") or live.get("description") or "Production repository"
        stack = feat.get("stack") or live.get("primary_language") or "Engineering"
        stars = int(live.get("stars") or 0)
        pushed = (live.get("pushed_at") or "")[:10] or "—"
        status = "LIVE DEPLOY" if demo_url else (feat.get("status") or ("ACTIVE" if live else "PORTFOLIO"))

        rows.append(
            {
                "repo": matched_name,
                "display_name": feat.get("display_name") or matched_name,
                "url": repo_url,
                "demo_url": demo_url,
                "scope": scope,
                "stack": stack,
                "stars": stars,
                "pushed": pushed,
                "status": status,
                "primary_language": live.get("primary_language") or "",
            }
        )
        for cand in candidates:
            seen.add(cand.lower())
        seen.add(matched_name.lower())

    remaining = [
        r
        for r in telemetry.get("repos", [])
        if r.get("name")
        and r["name"].lower() not in seen
        and r["name"].lower() not in excluded
        and not r.get("archived")
    ]
    remaining.sort(key=lambda r: (-int(r.get("stars") or 0), -(int(bool(r.get("homepage")))), r.get("pushed_at") or ""))

    for r in remaining:
        if len(rows) >= max_rows:
            break
        topics = r.get("topics") or []
        lang = r.get("primary_language") or "Systems"
        stack = " · ".join([lang] + topics[:2]) if topics else lang
        demo_url = (r.get("homepage") or "").strip()
        rows.append(
            {
                "repo": r["name"],
                "display_name": r["name"],
                "url": r["url"],
                "demo_url": demo_url,
                "scope": r.get("description") or "Active public engineering repository",
                "stack": stack,
                "stars": int(r.get("stars") or 0),
                "pushed": (r.get("pushed_at") or "")[:10] or "—",
                "status": "LIVE DEPLOY" if demo_url else "OPEN SOURCE",
                "primary_language": lang,
            }
        )
        seen.add(r["name"].lower())

    return rows[:max_rows]


def _render_projects_markdown(rows):
    if not rows:
        return "_No active public systems indexed yet._"

    pills = []
    for r in rows:
        label = _badge_quote(r["display_name"].upper())
        star_word = "STAR" if r["stars"] == 1 else "STARS"
        stat_txt = f"{r['stars']} {star_word}" if r["stars"] > 0 else (r["primary_language"] or r["status"])
        msg = _badge_quote(stat_txt.upper())
        color = "0f766e" if r["demo_url"] else "1d4ed8"
        pills.append(
            f'  <a href="{r["url"]}" target="_blank" rel="noopener noreferrer">'
            f'<img src="https://img.shields.io/badge/{label}-{msg}-{color}?style=for-the-badge&logo=github&logoColor=white&labelColor=0f172a" alt="{_clean_md_cell(r["display_name"])}" />'
            f"</a>"
        )
        if r["demo_url"]:
            demo_lbl = _badge_quote(f"{r['repo']} LIVE".upper())
            pills.append(
                f'  <a href="{r["demo_url"]}" target="_blank" rel="noopener noreferrer">'
                f'<img src="https://img.shields.io/badge/{demo_lbl}-DEPLOYED-047857?style=for-the-badge&logo=vercel&logoColor=white&labelColor=0f172a" alt="{_clean_md_cell(r["repo"])} Live Demo" />'
                f"</a>"
            )

    return '<p align="center">\n' + "\n".join(pills) + "\n</p>"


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
        status = _clean_md_cell(cert.get("status", "COMPLETED"))
        verify_url = (cert.get("verify_url") or "").strip()

        status_color = "d97706" if "PROGRESS" in status.upper() else "047857"
        status_pill = (
            f'<img src="https://img.shields.io/badge/STATUS-{_badge_quote(status)}-{status_color}?style=flat-square&labelColor=0f172a" alt="{status}" />'
        )
        verify_pill = ""
        if verify_url:
            verify_pill = (
                f' <a href="{verify_url}" target="_blank" rel="noopener noreferrer">'
                f'<img src="https://img.shields.io/badge/VERIFY_CREDENTIAL-OPEN_PROOF-0f766e?style=flat-square&labelColor=0f172a" alt="Verify {title}" />'
                f"</a>"
            )

        img_rel = (cert.get("image") or "").strip()
        img_block = ""
        if img_rel and (ROOT / img_rel).is_file():
            img_block = f'\n<p align="center"><img src="{img_rel}" alt="{title}" width="540" /></p>\n'

        blocks.append(
            f"<details>\n"
            f"<summary><b>{idx:02d} &middot; Flip Certificate Card — Inspect Details &amp; Verification ({title})</b></summary>\n"
            f"<blockquote>\n"
            f"<p>{status_pill}{verify_pill}</p>\n"
            f"<ul>\n"
            f"  <li><b>Issuer:</b> {issuer}</li>\n"
            f"  <li><b>Credential ID:</b> <code>{cred_id}</code></li>\n"
            f"  <li><b>Issued / Track:</b> <code>{issued}</code></li>\n"
            f"  <li><b>Domain Competencies:</b> {domain}</li>\n"
            f"</ul>\n"
            f"{img_block}"
            f"</blockquote>\n"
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
        "cta-portfolio-light.svg",
        "cta-portfolio-dark.svg",
        "about-dossier-light.svg",
        "about-dossier-dark.svg",
        "secops-pipeline-light.svg",
        "secops-pipeline-dark.svg",
        "security-arsenal-light.svg",
        "security-arsenal-dark.svg",
        "fullstack-matrix-light.svg",
        "fullstack-matrix-dark.svg",
        "projects-grid-light.svg",
        "projects-grid-dark.svg",
        "cert-cards-light.svg",
        "cert-cards-dark.svg",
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
    """Create placeholder SVGs only when real generated files do not exist."""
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
        # Never overwrite existing real generated files in profile-3d-contrib/ or snake-*.svg
        if not path.is_file():
            path.write_text(
                render_graph_placeholder(theme, title, subtitle, height=height),
                encoding="utf-8",
                newline="\n",
            )


def _cleanup_obsolete_svgs():
    for filename in OBSOLETE_SVGS:
        target = GEN_DIR / filename
        if target.is_file():
            target.unlink()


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
                "repo_count": int(x.get("repo_count") or 1),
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
    _cleanup_obsolete_svgs()

    for theme in ("light", "dark"):
        _write_if_changed(GEN_DIR / f"hero-sdn-{theme}.svg", render_hero_sdn(theme, profile, telemetry))
        _write_if_changed(GEN_DIR / f"cta-portfolio-{theme}.svg", render_cta_portfolio(theme, profile))
        _write_if_changed(GEN_DIR / f"about-dossier-{theme}.svg", render_about_dossier(theme, profile))
        _write_if_changed(GEN_DIR / f"secops-pipeline-{theme}.svg", render_secops_pipeline(theme))
        _write_if_changed(GEN_DIR / f"security-arsenal-{theme}.svg", render_security_arsenal(theme, profile))
        _write_if_changed(GEN_DIR / f"fullstack-matrix-{theme}.svg", render_fullstack_matrix(theme, profile))
        _write_if_changed(GEN_DIR / f"projects-grid-{theme}.svg", render_projects_grid(theme, project_rows))
        _write_if_changed(GEN_DIR / f"cert-cards-{theme}.svg", render_cert_cards(theme, certifications))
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
