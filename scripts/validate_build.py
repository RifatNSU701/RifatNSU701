import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
SVG_DIRS = [ROOT / "assets" / "generated", ROOT / "profile-3d-contrib"]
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

    for marker in ("PROJECTS", "CERTS"):
        start_tag = f"<!-- SYNC:{marker}:START -->"
        end_tag = f"<!-- SYNC:{marker}:END -->"
        s_count = text.count(start_tag)
        e_count = text.count(end_tag)
        if s_count != 1 or e_count != 1 or text.index(start_tag) >= text.index(end_tag):
            errors.append(f"README.md: Unbalanced or missing SYNC markers for {marker}")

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

    return errors


def _validate_workflows():
    errors = []
    required_snippets = {
        WORKFLOW_FILES[0]: ["schedule:", "workflow_dispatch:", "concurrency:", "contents: write", "scripts/sync_profile.py", "scripts/validate_build.py"],
        WORKFLOW_FILES[1]: ["schedule:", "workflow_dispatch:", "concurrency:", "contents: write", "Platane/snk/svg-only@v3", "yoshi389111/github-profile-3d-contrib@latest", "scripts/validate_build.py"],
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
