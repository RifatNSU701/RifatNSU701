import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
SVG_DIRS = [
    ROOT / "assets" / "generated",
    ROOT / "assets" / "generated" / "skills",
    ROOT / "assets" / "generated" / "projects",
    ROOT / "assets" / "generated" / "certs",
    ROOT / "profile-3d-contrib",
]
WORKFLOW_FILES = [
    ROOT / ".github" / "workflows" / "sync-telemetry.yml",
    ROOT / ".github" / "workflows" / "sync-graphs.yml",
]


def _local_tag(tag):
    return tag.split("}", 1)[-1].lower()


def _validate_svg(svg_path):
    errors = []
    raw = svg_path.read_text(encoding="utf-8")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"{svg_path.relative_to(ROOT)}: XML parse error: {exc}"]

    if _local_tag(root.tag) != "svg":
        errors.append(f"{svg_path.relative_to(ROOT)}: Root element is not <svg>")

    vb = (root.attrib.get("viewBox") or "").strip()
    parts = vb.split()
    if len(parts) != 4:
        errors.append(f"{svg_path.relative_to(ROOT)}: Missing or invalid viewBox '{vb}'")
    else:
        try:
            _, _, w, h = (float(p) for p in parts)
            if w <= 0 or h <= 0:
                errors.append(f"{svg_path.relative_to(ROOT)}: viewBox width/height must be > 0")
        except ValueError:
            errors.append(f"{svg_path.relative_to(ROOT)}: Non-numeric viewBox '{vb}'")

    for elem in root.iter():
        tag = _local_tag(elem.tag)
        if tag == "script":
            errors.append(f"{svg_path.relative_to(ROOT)}: Forbidden <script> element found")

        if tag == "style" and elem.text and "@import" in elem.text:
            errors.append(f"{svg_path.relative_to(ROOT)}: Forbidden @import inside <style>")

        for attr_name, attr_val in elem.attrib.items():
            clean_attr = _local_tag(attr_name)
            if clean_attr.startswith("on"):
                errors.append(f"{svg_path.relative_to(ROOT)}: Forbidden inline handler '{attr_name}'")
            if clean_attr == "href" and tag in {"animate", "set", "animatemotion", "animatetransform", "mpath"}:
                errors.append(f"{svg_path.relative_to(ROOT)}: Forbidden href usage on <{tag}>")

        if tag in {"animate", "set"}:
            target_attr = (elem.attrib.get("attributeName") or "").strip().lower()
            if target_attr in {"href", "xlink:href"}:
                errors.append(f"{svg_path.relative_to(ROOT)}: Forbidden animation of '{target_attr}'")

    return errors


def _validate_readme():
    errors = []
    if not README_PATH.is_file():
        return ["README.md is missing"]
    text = README_PATH.read_text(encoding="utf-8")

    for marker in ("SKILLS", "PROJECTS", "CERTS"):
        start_tag = f"<!-- SYNC:{marker}:START -->"
        end_tag = f"<!-- SYNC:{marker}:END -->"
        s_count = text.count(start_tag)
        e_count = text.count(end_tag)
        if s_count != 1 or e_count != 1 or text.index(start_tag) >= text.index(end_tag):
            errors.append(f"README.md: Unbalanced or missing SYNC markers for {marker}")

    if re.search(r"(?m)^\|.+\|\s*$", text):
        errors.append("README.md: Plain Markdown pipe table found; use visual cards instead")

    pictures = re.findall(r"<picture>(.*?)</picture>", text, flags=re.DOTALL | re.IGNORECASE)
    if not pictures:
        errors.append("README.md: No <picture> blocks found")
    for idx, pic in enumerate(pictures, start=1):
        has_dark = bool(re.search(r'prefers-color-scheme:\s*dark', pic))
        has_img = bool(re.search(r'<img\s+[^>]*src="([^"]+)"', pic))
        if not has_dark or not has_img:
            errors.append(f"README.md: <picture> block #{idx} missing dark source or fallback <img>")

    local_refs = set()
    for match in re.findall(r'(?:src|srcset)="([^"]+)"', text):
        if not match.startswith(("http://", "https://", "mailto:")):
            local_refs.add(match)
    for match in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text):
        if not match.startswith(("http://", "https://")):
            local_refs.add(match)

    for rel in sorted(local_refs):
        if not (ROOT / rel).is_file():
            errors.append(f"README.md: Referenced local asset missing: {rel}")

    if not re.search(r'<a\s+href="https://www\.rifatkhan\.tech/"[^>]*>\s*<picture>.*?cta-portfolio-(?:light|dark)\.svg', text, flags=re.DOTALL | re.IGNORECASE):
        errors.append("README.md: Missing clickable cta-portfolio banner linking to https://www.rifatkhan.tech/")

    skill_links = re.findall(
        r'<a\s+href="([^"]*)"[^>]*>\s*<picture>.*?assets/generated/skills/[^"]+\.svg.*?</picture>\s*</a>',
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    if not skill_links:
        errors.append("README.md: No clickable skill logo cards found")
    for href in skill_links:
        if not href.startswith("https://"):
            errors.append(f"README.md: Invalid skill card href '{href}'")

    project_links = re.findall(
        r'<a\s+href="([^"]*)"[^>]*>\s*<picture>.*?assets/generated/projects/card-\d+-(?:light|dark)\.svg.*?</picture>\s*</a>',
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    if len(project_links) != 4:
        errors.append(f"README.md: Expected 4 clickable 2x2 project cards, found {len(project_links)}")
    for href in project_links:
        if not href.startswith("https://"):
            errors.append(f"README.md: Invalid project card href '{href}'")

    cert_cards = re.findall(r'assets/generated/certs/cert-\d+-(?:light|dark)\.svg', text)
    if not cert_cards:
        errors.append("README.md: No graphical certification cards found")
    if "Flip Certificate Card" not in text:
        errors.append("README.md: Missing interactive Flip Certificate Card details panel")

    for req_asset in (
        "assets/generated/analytics-contributions-dark.svg",
        "assets/generated/analytics-contributions-light.svg",
        "assets/generated/analytics-languages-dark.svg",
        "assets/generated/analytics-languages-light.svg",
        "assets/generated/snake-dark.svg",
        "assets/generated/snake-light.svg",
        "profile-3d-contrib/profile-night-view.svg",
        "profile-3d-contrib/profile-green-animate.svg",
    ):
        if req_asset not in text:
            errors.append(f"README.md: Missing required visual asset reference: {req_asset}")

    for protected in (
        ROOT / "assets" / "generated" / "snake-light.svg",
        ROOT / "assets" / "generated" / "snake-dark.svg",
        ROOT / "profile-3d-contrib" / "profile-night-view.svg",
        ROOT / "profile-3d-contrib" / "profile-green-animate.svg",
        ROOT / "profile-3d-contrib" / "profile-night-rainbow.svg",
        ROOT / "profile-3d-contrib" / "profile-night-green.svg",
        ROOT / "profile-3d-contrib" / "profile-gitblock.svg",
    ):
        if protected.is_file() and "AWAITING SYNC-GRAPHS WORKFLOW" in protected.read_text(encoding="utf-8"):
            errors.append(f"{protected.relative_to(ROOT)}: Placeholder detected instead of real graph asset")

    return errors


def _validate_workflows():
    errors = []
    required_snippets = {
        WORKFLOW_FILES[0]: [
            "schedule:",
            "workflow_dispatch:",
            "concurrency:",
            "contents: write",
            'git config user.name "Profile Sync"',
            'git config user.email "sync@rifatkhan.invalid"',
            "scripts/sync_profile.py",
            "scripts/validate_build.py",
        ],
        WORKFLOW_FILES[1]: [
            "schedule:",
            "workflow_dispatch:",
            "concurrency:",
            "contents: write",
            'git config user.name "Profile Sync"',
            'git config user.email "sync@rifatkhan.invalid"',
            "GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}",
            "Platane/snk/svg-only@v3",
            "yoshi389111/github-profile-3d-contrib@latest",
            "scripts/validate_build.py",
        ],
    }
    for wf_path, snippets in required_snippets.items():
        if not wf_path.is_file():
            errors.append(f"Missing workflow file: {wf_path.relative_to(ROOT)}")
            continue
        content = wf_path.read_text(encoding="utf-8")
        for snip in snippets:
            if snip not in content:
                errors.append(f"{wf_path.relative_to(ROOT)}: Missing expected directive '{snip}'")
    return errors


def main():
    errors = []
    svg_count = 0
    for directory in SVG_DIRS:
        if not directory.is_dir():
            errors.append(f"Missing SVG directory: {directory.relative_to(ROOT)}")
            continue
        for svg_file in sorted(directory.glob("*.svg")):
            svg_count += 1
            errors.extend(_validate_svg(svg_file))

    if svg_count == 0:
        errors.append("No SVG files found to validate")

    errors.extend(_validate_readme())
    errors.extend(_validate_workflows())

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Validation passed: {svg_count} SVGs, README.md, and 2 workflows verified.")


if __name__ == "__main__":
    main()
