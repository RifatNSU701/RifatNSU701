import html
import json
import math
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_PATH = ROOT / ".cache" / "icon_paths.json"
SKILLS_DIR = ROOT / "assets" / "generated" / "skills"

MONO_FONT = "'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace"

TILE_THEMES = {
    "light": {
        "surface": "#F8FAFC",
        "elevated": "#FFFFFF",
        "hairline": "#CBD5E1",
        "grid": "#E2E8F0",
        "ink": "#0F172A",
        "muted": "#64748B",
        "tick": "#94A3B8",
    },
    "dark": {
        "surface": "#161B22",
        "elevated": "#0D1117",
        "hairline": "#30363D",
        "grid": "#21262D",
        "ink": "#E6EDF3",
        "muted": "#8B949E",
        "tick": "#484F58",
    },
}

SHAPE_TAGS = {"path", "circle", "rect", "polygon", "polyline", "line", "ellipse"}
GEOM_ATTRS = (
    "d",
    "cx",
    "cy",
    "r",
    "rx",
    "ry",
    "x",
    "y",
    "width",
    "height",
    "points",
    "x1",
    "y1",
    "x2",
    "y2",
    "fill-rule",
    "clip-rule",
    "stroke-width",
    "stroke-linecap",
    "stroke-linejoin",
)

# Clean geometric vector fallbacks used only when a niche tool is unavailable on CDNs or offline.
GEOMETRIC_FALLBACKS = {
    "nmap": {
        "source": "geometric-fallback",
        "viewBox": "0 0 24 24",
        "elements": [
            {
                "tag": "path",
                "attrs": {
                    "d": "M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12Z",
                    "fill": "none",
                    "stroke": "__BRAND__",
                    "stroke-width": "2",
                    "stroke-linejoin": "round",
                },
            },
            {"tag": "circle", "attrs": {"cx": "12", "cy": "12", "r": "3.4", "fill": "__BRAND__"}},
            {"tag": "circle", "attrs": {"cx": "12", "cy": "12", "r": "1.3", "fill": "__BG__"}},
        ],
    },
    "wazuh": {
        "source": "geometric-fallback",
        "viewBox": "0 0 24 24",
        "elements": [
            {
                "tag": "path",
                "attrs": {
                    "d": "M12 2.2 20 5.6v6c0 5.2-3.4 8.6-8 10.2-4.6-1.6-8-5-8-10.2v-6L12 2.2Z",
                    "fill": "__BRAND__",
                },
            },
            {
                "tag": "path",
                "attrs": {
                    "d": "M7.2 12.2c1.2-3 3-4.6 4.8-4.6s3.6 1.6 4.8 4.6c-1.7-1.1-3.1-1.6-4.8-1.6s-3.1.5-4.8 1.6Z",
                    "fill": "__BG__",
                },
            },
            {
                "tag": "path",
                "attrs": {
                    "d": "M8.6 14.3c2 1.8 4.8 1.8 6.8 0",
                    "fill": "none",
                    "stroke": "__BG__",
                    "stroke-width": "1.8",
                    "stroke-linecap": "round",
                },
            },
        ],
    },
    "packet-tracer": {
        "source": "geometric-fallback",
        "viewBox": "0 0 24 24",
        "elements": [
            {
                "tag": "polygon",
                "attrs": {
                    "points": "12,2.5 20,7.2 20,16.8 12,21.5 4,16.8 4,7.2",
                    "fill": "none",
                    "stroke": "__BRAND__",
                    "stroke-width": "1.8",
                    "stroke-linejoin": "round",
                },
            },
            {
                "tag": "path",
                "attrs": {
                    "d": "M7.5 12h9M12 7.5v9",
                    "fill": "none",
                    "stroke": "__BRAND__",
                    "stroke-width": "1.6",
                    "stroke-linecap": "round",
                },
            },
            {"tag": "circle", "attrs": {"cx": "12", "cy": "12", "r": "2.4", "fill": "__BRAND__"}},
            {"tag": "circle", "attrs": {"cx": "7.5", "cy": "12", "r": "1.5", "fill": "__BRAND__"}},
            {"tag": "circle", "attrs": {"cx": "16.5", "cy": "12", "r": "1.5", "fill": "__BRAND__"}},
        ],
    },
    "generic": {
        "source": "geometric-fallback",
        "viewBox": "0 0 24 24",
        "elements": [
            {
                "tag": "polygon",
                "attrs": {
                    "points": "12,2.5 20.5,7.3 20.5,16.7 12,21.5 3.5,16.7 3.5,7.3",
                    "fill": "none",
                    "stroke": "__BRAND__",
                    "stroke-width": "1.9",
                    "stroke-linejoin": "round",
                },
            },
            {"tag": "circle", "attrs": {"cx": "12", "cy": "12", "r": "3.4", "fill": "__BRAND__"}},
        ],
    },
}


def _local_tag(tag):
    return tag.split("}", 1)[-1].lower()


def _fetch_text(url, timeout=10):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "RifatNSU701-SkillIcons/1.0",
            "Accept": "image/svg+xml, text/plain, */*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _extract_svg_geometry(svg_text, source_label):
    root = ET.fromstring(svg_text)
    if _local_tag(root.tag) != "svg":
        raise ValueError("Not an SVG root")

    vb = (root.attrib.get("viewBox") or "").strip()
    if len(vb.split()) != 4:
        w_raw = (root.attrib.get("width") or "24").replace("px", "").strip()
        h_raw = (root.attrib.get("height") or "24").replace("px", "").strip()
        try:
            vb = f"0 0 {float(w_raw):g} {float(h_raw):g}"
        except ValueError:
            vb = "0 0 24 24"

    elements = []

    def _walk(node, in_defs=False):
        tag = _local_tag(node.tag)
        if tag == "defs":
            in_defs = True
        if not in_defs and tag in SHAPE_TAGS:
            attrs = {}
            for k in GEOM_ATTRS:
                if k in node.attrib and node.attrib[k] != "":
                    attrs[k] = node.attrib[k]

            raw_fill = (node.attrib.get("fill") or "").strip().lower()
            raw_stroke = (node.attrib.get("stroke") or "").strip().lower()
            if raw_fill == "none":
                if raw_stroke and raw_stroke != "none":
                    attrs["fill"] = "none"
                    attrs["stroke"] = "__BRAND__"
                    attrs.setdefault("stroke-width", "1.6")
                else:
                    return
            elif raw_fill in {"#fff", "#ffffff", "white"}:
                attrs["fill"] = "__BG__"
            else:
                attrs["fill"] = "__BRAND__"

            if attrs:
                elements.append({"tag": tag, "attrs": attrs})

        for child in node:
            _walk(child, in_defs)

    _walk(root)
    if not elements:
        raise ValueError("No vector elements extracted")

    return {"source": source_label, "viewBox": vb, "elements": elements}


def _fetch_official_icon(tool):
    for si_slug in tool.get("si_slugs") or []:
        url = f"https://cdn.simpleicons.org/{si_slug}"
        try:
            svg_text = _fetch_text(url)
            return _extract_svg_geometry(svg_text, f"simpleicons:{si_slug}")
        except (urllib.error.URLError, urllib.error.HTTPError, ET.ParseError, ValueError, OSError):
            continue

    for dv_path in tool.get("devicons") or []:
        for base in (
            "https://raw.githubusercontent.com/devicons/devicon/master/icons/",
            "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/",
        ):
            try:
                svg_text = _fetch_text(base + dv_path)
                return _extract_svg_geometry(svg_text, f"devicon:{dv_path}")
            except (urllib.error.URLError, urllib.error.HTTPError, ET.ParseError, ValueError, OSError):
                continue

    return None


def load_icon_cache():
    if CACHE_PATH.is_file():
        try:
            data = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (ValueError, OSError):
            pass
    return {}


def save_icon_cache(cache):
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(
        json.dumps(cache, indent=2, sort_keys=True, ensure_ascii=False),
        encoding="utf-8",
        newline="\n",
    )


def resolve_icon_geometry(tool, cache):
    slug = tool["slug"]
    cached = cache.get(slug)
    if (
        isinstance(cached, dict)
        and cached.get("elements")
        and cached.get("source") != "geometric-fallback"
    ):
        return cached, False

    fetched = _fetch_official_icon(tool)
    if fetched:
        cache[slug] = fetched
        return fetched, True

    if isinstance(cached, dict) and cached.get("elements"):
        return cached, False

    fallback = GEOMETRIC_FALLBACKS.get(slug) or GEOMETRIC_FALLBACKS["generic"]
    cache[slug] = fallback
    return fallback, True


def _render_vector_group(icon_data, brand_color, bg_color, cx=62.0, cy=35.0, target_size=26.0):
    vb_parts = [float(x) for x in str(icon_data.get("viewBox") or "0 0 24 24").split()]
    if len(vb_parts) != 4 or vb_parts[2] <= 0 or vb_parts[3] <= 0:
        vx, vy, vw, vh = 0.0, 0.0, 24.0, 24.0
    else:
        vx, vy, vw, vh = vb_parts

    scale = target_size / max(vw, vh)
    tx = cx - (vx + vw / 2.0) * scale
    ty = cy - (vy + vh / 2.0) * scale

    rendered = []
    for elem in icon_data.get("elements") or []:
        tag = elem["tag"]
        if tag not in SHAPE_TAGS:
            continue
        attr_parts = []
        for k, v in (elem.get("attrs") or {}).items():
            val = str(v).replace("__BRAND__", brand_color).replace("__BG__", bg_color)
            attr_parts.append(f'{k}="{html.escape(val, quote=True)}"')
        rendered.append(f'<{tag} {" ".join(attr_parts)}/>')

    return (
        f'<g transform="translate({tx:.3f}, {ty:.3f}) scale({scale:.5f})">'
        + "".join(rendered)
        + "</g>"
    )


def render_skill_tile(tool, icon_data, theme_name, index_in_row):
    t = TILE_THEMES[theme_name]
    name = str(tool["name"])
    brand_color = tool.get(f"{theme_name}_color") or ("#0F766E" if theme_name == "light" else "#2DD4BF")
    delay = round(index_in_row * 0.15, 2)
    font_size = 8.4 if len(name) >= 12 else (9.0 if len(name) >= 10 else 9.6)
    safe_name = html.escape(name, quote=True)
    vector_group = _render_vector_group(icon_data, brand_color, t["elevated"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 124 96" width="124" height="96" role="img" aria-label="{safe_name}">
  <defs>
    <pattern id="sk-dots-{html.escape(tool['slug'], quote=True)}-{theme_name}" width="12" height="12" patternUnits="userSpaceOnUse">
      <circle cx="1.2" cy="1.2" r="0.7" fill="{t['grid']}"/>
    </pattern>
  </defs>
  <style>
    .tile-wave {{
      animation: tileWave 3.2s ease-in-out {delay:.2f}s infinite;
    }}
    .tile-scan {{
      stroke-dasharray: 54 322;
      animation: borderScan 4.8s linear {delay:.2f}s infinite;
    }}
    .status-dot {{
      animation: dotPulse 2.4s ease-in-out {delay:.2f}s infinite;
    }}
    @keyframes tileWave {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-3.5px); }}
    }}
    @keyframes borderScan {{
      from {{ stroke-dashoffset: 376; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes dotPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.32; }}
    }}
  </style>
  <g class="tile-wave">
    <rect x="5" y="7" width="114" height="82" rx="10" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.2"/>
    <rect x="9" y="11" width="106" height="74" rx="7" fill="url(#sk-dots-{html.escape(tool['slug'], quote=True)}-{theme_name})"/>
    <rect class="tile-scan" x="5" y="7" width="114" height="82" rx="10" fill="none" stroke="{brand_color}" stroke-width="1.5" stroke-opacity="0.72"/>

    <path d="M 11 16 L 11 12 L 15 12 M 113 16 L 113 12 L 109 12 M 11 80 L 11 84 L 15 84 M 113 80 L 113 84 L 109 84" fill="none" stroke="{t['tick']}" stroke-width="1" stroke-linecap="round"/>

    <circle class="status-dot" cx="105" cy="17" r="2.6" fill="{brand_color}"/>

    <rect x="40" y="14" width="44" height="42" rx="9" fill="{t['elevated']}" stroke="{t['hairline']}" stroke-width="1"/>
    {vector_group}

    <text x="62" y="72.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="{font_size}" font-weight="700" letter-spacing="0.02em" fill="{t['ink']}">{safe_name}</text>
    <rect x="34" y="80" width="56" height="2" rx="1" fill="{brand_color}" fill-opacity="0.65"/>
  </g>
</svg>'''


def _write_if_changed(path, content):
    if path.is_file() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return True


def sync_all_skill_icons(profile):
    categories = profile.get("skill_categories") or []
    cache = load_icon_cache()
    cache_dirty = False
    generated_files = 0
    expected_slugs = set()

    SKILLS_DIR.mkdir(parents=True, exist_ok=True)

    for cat in categories:
        for idx, tool in enumerate(cat.get("tools") or []):
            slug = tool["slug"]
            expected_slugs.add(slug)
            icon_data, updated = resolve_icon_geometry(tool, cache)
            if updated:
                cache_dirty = True
            for theme_name in ("light", "dark"):
                svg_content = render_skill_tile(tool, icon_data, theme_name, idx)
                out_path = SKILLS_DIR / f"{slug}-{theme_name}.svg"
                if _write_if_changed(out_path, svg_content):
                    generated_files += 1

    # Remove stale tiles no longer listed in profile.json
    for existing in SKILLS_DIR.glob("*.svg"):
        stem = existing.stem
        base_slug = stem[:-6] if stem.endswith("-light") else (stem[:-5] if stem.endswith("-dark") else stem)
        if base_slug not in expected_slugs:
            existing.unlink()

    if cache_dirty or not CACHE_PATH.is_file():
        save_icon_cache(cache)

    return len(expected_slugs), generated_files


if __name__ == "__main__":
    profile_data = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
    total_tools, written = sync_all_skill_icons(profile_data)
    print(f"Skill icons synced: {total_tools} tools ({written} SVG files updated).")
