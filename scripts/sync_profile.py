import html
import hashlib
import json
import re
from pathlib import Path

from github_client import fetch_github_telemetry
from skill_icons import sync_all_skill_icons
from svg_engine import (
    render_about_dossier,
    render_action_pill,
    render_analytics_contributions,
    render_analytics_languages,
    render_cert_card,
    render_credential_ledger,
    render_cta_portfolio,
    render_graph_placeholder,
    render_hero_sdn,
    render_project_card,
    render_secops_pipeline,
    render_security_arsenal,
    render_skill_category_header,
    render_social_pill,
    render_systems_bus,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
GEN_DIR = ROOT / "assets" / "generated"
SKILLS_DIR = GEN_DIR / "skills"
PROJECTS_DIR = GEN_DIR / "projects"
CERTS_DIR = GEN_DIR / "certs"
CONTRIB_DIR = ROOT / "profile-3d-contrib"
CACHE_DIR = ROOT / ".cache"
README_PATH = ROOT / "README.md"


def _load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _slug_key(name):
    return re.sub(r"[^a-z0-9]", "", str(name or "").lower())


def _build_project_rows(profile, telemetry):
    username = profile["username"]
    max_rows = int(profile.get("max_projects_in_grid") or profile.get("max_projects_in_table") or 4)
    excluded = {x.lower() for x in (profile.get("excluded_repos") or [username])}
    portfolio_root = ((profile.get("links") or {}).get("portfolio") or "").strip().rstrip("/")

    live_by_exact = {}
    live_by_norm = {}
    for repo_obj in telemetry.get("repos", []):
        name = repo_obj.get("name")
        if not name:
            continue
        live_by_exact[name.lower()] = repo_obj
        live_by_norm.setdefault(_slug_key(name), repo_obj)

    rows = []
    seen = set()

    for feat in profile.get("featured_systems", []):
        if len(rows) >= max_rows:
            break
        candidates = [feat["repo"]] + list(feat.get("aliases") or [])
        if any(c.lower() in excluded for c in candidates):
            continue

        live = {}
        matched_name = feat["repo"]
        for cand in candidates:
            hit = live_by_exact.get(cand.lower()) or live_by_norm.get(_slug_key(cand))
            if hit:
                live = hit
                matched_name = hit["name"]
                break

        repo_url = live.get("url") or f"https://github.com/{username}/{matched_name}"
        feat_demo = (feat.get("demo_url") or "").strip()
        gh_homepage = (live.get("homepage") or "").strip()
        if feat_demo:
            demo_url = feat_demo
        elif feat.get("use_github_homepage", True) and gh_homepage and gh_homepage.rstrip("/") != portfolio_root:
            demo_url = gh_homepage
        else:
            demo_url = ""

        scope = feat.get("architecture_scope") or live.get("description") or "Production repository"
        stack = feat.get("stack") or live.get("primary_language") or "Engineering"
        stars = int(live.get("stars") or 0)
        forks = int(live.get("forks") or 0)
        pushed = (live.get("pushed_at") or "")[:10] or "—"
        rows.append(
            {
                "username": username,
                "repo": matched_name,
                "display_name": feat.get("display_name") or matched_name,
                "url": repo_url,
                "demo_url": demo_url,
                "scope": scope,
                "stack": stack,
                "stars": stars,
                "forks": forks,
                "pushed": pushed,
                "primary_language": live.get("primary_language") or "",
                "live_matched": bool(live),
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
    remaining.sort(key=lambda r: (-int(r.get("stars") or 0), r.get("pushed_at") or ""))

    for r in remaining:
        if len(rows) >= max_rows:
            break
        topics = r.get("topics") or []
        lang = r.get("primary_language") or "Systems"
        stack = " · ".join([lang] + topics[:2]) if topics else lang
        gh_homepage = (r.get("homepage") or "").strip()
        demo_url = gh_homepage if gh_homepage and gh_homepage.rstrip("/") != portfolio_root else ""
        rows.append(
            {
                "username": username,
                "repo": r["name"],
                "display_name": r["name"],
                "url": r["url"],
                "demo_url": demo_url,
                "scope": r.get("description") or "Active public engineering repository",
                "stack": stack,
                "stars": int(r.get("stars") or 0),
                "forks": int(r.get("forks") or 0),
                "pushed": (r.get("pushed_at") or "")[:10] or "—",
                "primary_language": lang,
                "live_matched": True,
            }
        )
        seen.add(r["name"].lower())

    return rows[:max_rows]


def _render_skills_markdown(profile):
    categories = profile.get("skill_categories") or []
    if not categories:
        return "_No skill categories configured in `data/profile.json`._"

    blocks = []
    for cat in categories:
        cat_id = cat["cat_id"]
        title = html.escape(cat.get("title") or "Technical Stack", quote=True)
        header_block = (
            f'<picture>\n'
            f'  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/skills-hdr-{cat_id}-dark.svg" />\n'
            f'  <img src="assets/generated/skills-hdr-{cat_id}-light.svg" alt="{title}" width="100%" />\n'
            f'</picture>'
        )

        tile_links = []
        for tool in cat.get("tools") or []:
            slug = tool["slug"]
            url = html.escape(tool["url"], quote=True)
            name = html.escape(tool["name"], quote=True)
            tile_links.append(
                f'  <a href="{url}" target="_blank" rel="noopener noreferrer">'
                f'<picture>'
                f'<source media="(prefers-color-scheme: dark)" srcset="assets/generated/skills/{slug}-dark.svg" />'
                f'<img src="assets/generated/skills/{slug}-light.svg" width="118" alt="{name}" />'
                f'</picture></a>'
            )

        tiles_block = '<p align="center">\n' + "\n".join(tile_links) + "\n</p>"
        blocks.append(f"{header_block}\n\n{tiles_block}")

    return "\n\n".join(blocks)


def _render_projects_markdown(rows):
    if not rows:
        return "_No active public systems indexed yet._"

    table_rows = []
    for i in range(0, len(rows), 2):
        cells = []
        for offset in range(2):
            pos = i + offset
            if pos >= len(rows):
                cells.append('      <td width="50%" valign="top"></td>')
                continue
            item = rows[pos]
            idx = pos + 1
            repo_url = html.escape(item["url"], quote=True)
            demo_url = html.escape(item.get("demo_url") or "", quote=True)
            name = html.escape(item.get("display_name") or item["repo"], quote=True)

            action_pills = []
            if demo_url:
                action_pills.append(
                    f'<a href="{demo_url}" target="_blank" rel="noopener noreferrer">'
                    f'<picture>'
                    f'<source media="(prefers-color-scheme: dark)" srcset="assets/generated/btn-live-dark.svg" />'
                    f'<img src="assets/generated/btn-live-light.svg" width="124" alt="Live Demo {name}" />'
                    f'</picture></a>'
                )
            action_pills.append(
                f'<a href="{repo_url}" target="_blank" rel="noopener noreferrer">'
                f'<picture>'
                f'<source media="(prefers-color-scheme: dark)" srcset="assets/generated/btn-source-dark.svg" />'
                f'<img src="assets/generated/btn-source-light.svg" width="124" alt="Source Code {name}" />'
                f'</picture></a>'
            )

            cells.append(
                f'      <td width="50%" valign="top" align="center">\n'
                f'        <a href="{repo_url}" target="_blank" rel="noopener noreferrer">\n'
                f'          <picture>\n'
                f'            <source media="(prefers-color-scheme: dark)" srcset="assets/generated/projects/card-{idx}-dark.svg" />\n'
                f'            <img src="assets/generated/projects/card-{idx}-light.svg" alt="{name}" width="100%" />\n'
                f'          </picture>\n'
                f'        </a>\n'
                f'        <br />\n'
                f'        {" ".join(action_pills)}\n'
                f'      </td>'
            )
        table_rows.append("    <tr>\n" + "\n".join(cells) + "\n    </tr>")

    return '<table border="0" cellspacing="0" cellpadding="6" width="100%">\n' + "\n".join(table_rows) + "\n</table>"


def _render_certs_markdown(certifications):
    if not certifications:
        return "_No credentials indexed in `data/certifications.json`._"

    table_rows = []
    for i in range(0, len(certifications), 2):
        cells = []
        for offset in range(2):
            pos = i + offset
            if pos >= len(certifications):
                cells.append('      <td width="50%" valign="top"></td>')
                continue
            cert = certifications[pos]
            idx = pos + 1
            title = html.escape(cert.get("title") or "Credential", quote=True)
            issuer = html.escape(cert.get("issuer") or "Issuer", quote=True)
            issued = html.escape(cert.get("issued") or "Verified", quote=True)
            cred_id = html.escape(cert.get("credential_id") or "Verified", quote=True)
            domain = html.escape(cert.get("domain") or "Verified Competency", quote=True)
            status = html.escape(cert.get("status") or "COMPLETED", quote=True)
            verify_url = html.escape((cert.get("verify_url") or "").strip(), quote=True)

            img_rel = (cert.get("image") or "").strip()
            img_line = ""
            if img_rel and (ROOT / img_rel).is_file():
                safe_img = html.escape(img_rel, quote=True)
                img_line = f'          <img src="{safe_img}" alt="{title}" width="100%" /><br />\n'

            verify_line = (
                f'          <a href="{verify_url}" target="_blank" rel="noopener noreferrer"><b>Open Verification Proof &rarr;</b></a>\n'
                if verify_url
                else ""
            )

            cells.append(
                f'      <td width="50%" valign="top" align="left">\n'
                f'        <div align="center">\n'
                f'          <picture>\n'
                f'            <source media="(prefers-color-scheme: dark)" srcset="assets/generated/certs/cert-{idx}-dark.svg" />\n'
                f'            <img src="assets/generated/certs/cert-{idx}-light.svg" alt="{title}" width="100%" />\n'
                f'          </picture>\n'
                f'        </div>\n'
                f'        <details>\n'
                f'        <summary><b>Flip Certificate Card &mdash; Inspect Proof &amp; Verification</b></summary>\n'
                f'        <p>\n'
                f'          <b>Issuer:</b> {issuer}<br />\n'
                f'          <b>Status:</b> <code>{status}</code> &middot; <b>Issued:</b> <code>{issued}</code><br />\n'
                f'          <b>Credential ID:</b> <code>{cred_id}</code><br />\n'
                f'          <b>Domains:</b> {domain}<br />\n'
                f'{img_line}'
                f'{verify_line}'
                f'        </p>\n'
                f'        </details>\n'
                f'      </td>'
            )
        table_rows.append("    <tr>\n" + "\n".join(cells) + "\n    </tr>")

    return '<table border="0" cellspacing="0" cellpadding="6" width="100%">\n' + "\n".join(table_rows) + "\n</table>"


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
    for name in ("github_client.py", "skill_icons.py", "svg_engine.py", "sync_profile.py"):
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


def _expected_outputs_exist(profile, project_count, cert_count):
    names = [
        "hero-sdn-light.svg",
        "hero-sdn-dark.svg",
        "cta-portfolio-light.svg",
        "cta-portfolio-dark.svg",
        "pill-portfolio-light.svg",
        "pill-portfolio-dark.svg",
        "pill-linkedin-light.svg",
        "pill-linkedin-dark.svg",
        "pill-email-light.svg",
        "pill-email-dark.svg",
        "pill-github-light.svg",
        "pill-github-dark.svg",
        "btn-live-light.svg",
        "btn-live-dark.svg",
        "btn-source-light.svg",
        "btn-source-dark.svg",
        "about-dossier-light.svg",
        "about-dossier-dark.svg",
        "secops-pipeline-light.svg",
        "secops-pipeline-dark.svg",
        "security-arsenal-light.svg",
        "security-arsenal-dark.svg",
        "systems-bus-light.svg",
        "systems-bus-dark.svg",
        "credential-ledger-light.svg",
        "credential-ledger-dark.svg",
        "analytics-contributions-light.svg",
        "analytics-contributions-dark.svg",
        "analytics-languages-light.svg",
        "analytics-languages-dark.svg",
        "snake-light.svg",
        "snake-dark.svg",
    ]
    for cat in profile.get("skill_categories") or []:
        cid = cat["cat_id"]
        names.extend([f"skills-hdr-{cid}-light.svg", f"skills-hdr-{cid}-dark.svg"])

    skill_files = []
    for cat in profile.get("skill_categories") or []:
        for tool in cat.get("tools") or []:
            slug = tool["slug"]
            skill_files.extend([f"{slug}-light.svg", f"{slug}-dark.svg"])

    project_files = []
    for idx in range(1, project_count + 1):
        project_files.extend([f"card-{idx}-light.svg", f"card-{idx}-dark.svg"])

    cert_files = []
    for idx in range(1, cert_count + 1):
        cert_files.extend([f"cert-{idx}-light.svg", f"cert-{idx}-dark.svg"])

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
        and all((SKILLS_DIR / s).is_file() for s in skill_files)
        and all((PROJECTS_DIR / p).is_file() for p in project_files)
        and all((CERTS_DIR / c).is_file() for c in cert_files)
        and all((CONTRIB_DIR / n).is_file() for n in contrib)
    )


def _write_if_changed(path, content):
    if path.is_file() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return True


def _cleanup_extra_svgs(directory, expected_names):
    if not directory.is_dir():
        return
    for svg_file in directory.glob("*.svg"):
        if svg_file.name not in expected_names:
            svg_file.unlink()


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
        if path.exists() and path.stat().st_size > 0:
            # Protect existing workflow-generated Snake or 3D contribution graphs.
            continue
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
                "repo_count": int(x.get("repo_count") or 1),
                "color": x.get("color") or "#64748B",
            }
            for x in fb_langs[:7]
        ]

    project_rows = _build_project_rows(profile, telemetry)
    state_hash = _compute_state_hash(profile, certs_doc, telemetry, project_rows)

    hash_file = CACHE_DIR / "state_hash.json"
    if hash_file.is_file() and _expected_outputs_exist(profile, len(project_rows), len(certifications)):
        try:
            cached = json.loads(hash_file.read_text(encoding="utf-8"))
            if cached.get("hash") == state_hash:
                print(f"State unchanged ({state_hash[:12]}); skipping file writes.")
                return
        except (ValueError, OSError):
            pass

    _ensure_graph_placeholders()
    sync_all_skill_icons(profile)

    social_pills = [
        ("portfolio", "PORTFOLIO", "teal"),
        ("linkedin", "LINKEDIN", "cobalt"),
        ("email", "EMAIL ME", "crimson"),
        ("github", "GITHUB", "verified"),
    ]

    expected_proj_names = set()
    expected_cert_names = set()

    for theme in ("light", "dark"):
        _write_if_changed(GEN_DIR / f"hero-sdn-{theme}.svg", render_hero_sdn(theme, profile, telemetry))
        _write_if_changed(GEN_DIR / f"cta-portfolio-{theme}.svg", render_cta_portfolio(theme, profile))
        for p_kind, p_label, p_accent in social_pills:
            _write_if_changed(
                GEN_DIR / f"pill-{p_kind}-{theme}.svg",
                render_social_pill(theme, p_kind, p_label, p_accent),
            )
        _write_if_changed(GEN_DIR / f"btn-live-{theme}.svg", render_action_pill(theme, "live"))
        _write_if_changed(GEN_DIR / f"btn-source-{theme}.svg", render_action_pill(theme, "source"))
        _write_if_changed(GEN_DIR / f"about-dossier-{theme}.svg", render_about_dossier(theme, profile))
        _write_if_changed(GEN_DIR / f"secops-pipeline-{theme}.svg", render_secops_pipeline(theme))
        _write_if_changed(GEN_DIR / f"security-arsenal-{theme}.svg", render_security_arsenal(theme, profile))
        _write_if_changed(GEN_DIR / f"systems-bus-{theme}.svg", render_systems_bus(theme, project_rows))
        _write_if_changed(GEN_DIR / f"credential-ledger-{theme}.svg", render_credential_ledger(theme, len(certifications)))
        _write_if_changed(GEN_DIR / f"analytics-contributions-{theme}.svg", render_analytics_contributions(theme, telemetry))
        _write_if_changed(GEN_DIR / f"analytics-languages-{theme}.svg", render_analytics_languages(theme, telemetry))
        for cat in profile.get("skill_categories") or []:
            cid = cat["cat_id"]
            _write_if_changed(GEN_DIR / f"skills-hdr-{cid}-{theme}.svg", render_skill_category_header(theme, cat))
        for idx, proj in enumerate(project_rows, start=1):
            fname = f"card-{idx}-{theme}.svg"
            expected_proj_names.add(fname)
            _write_if_changed(PROJECTS_DIR / fname, render_project_card(theme, idx, proj))
        for idx, cert in enumerate(certifications, start=1):
            fname = f"cert-{idx}-{theme}.svg"
            expected_cert_names.add(fname)
            _write_if_changed(CERTS_DIR / fname, render_cert_card(theme, idx, cert))

    _cleanup_extra_svgs(PROJECTS_DIR, expected_proj_names)
    _cleanup_extra_svgs(CERTS_DIR, expected_cert_names)

    readme_text = README_PATH.read_text(encoding="utf-8")
    readme_text = _replace_sync_block(readme_text, "SKILLS", _render_skills_markdown(profile))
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
