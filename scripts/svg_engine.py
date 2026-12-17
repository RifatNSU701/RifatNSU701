import html
import math

SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_FONT = "'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace"

THEMES = {
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F8FAFC",
        "elevated": "#F1F5F9",
        "hairline": "#CBD5E1",
        "grid": "#E2E8F0",
        "ink_primary": "#0F172A",
        "ink_secondary": "#334155",
        "ink_muted": "#64748B",
        "teal": "#0F766E",
        "cobalt": "#1D4ED8",
        "crimson": "#DC2626",
        "verified": "#047857",
        "amber": "#D97706",
        "teal_soft": "#CCFBF1",
        "cobalt_soft": "#DBEAFE",
        "crimson_soft": "#FEE2E2",
        "verified_soft": "#D1FAE5",
        "amber_soft": "#FEF3C7",
    },
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "elevated": "#1C2128",
        "hairline": "#30363D",
        "grid": "#21262D",
        "ink_primary": "#E6EDF3",
        "ink_secondary": "#C9D1D9",
        "ink_muted": "#8B949E",
        "teal": "#2DD4BF",
        "cobalt": "#58A6FF",
        "crimson": "#F85149",
        "verified": "#3FB950",
        "amber": "#F59E0B",
        "teal_soft": "#134E4A",
        "cobalt_soft": "#1E3A8A",
        "crimson_soft": "#450A0A",
        "verified_soft": "#064E3B",
        "amber_soft": "#451A03",
    },
}


def wrap_lines(text, max_chars, max_lines=2):
    words = " ".join(str(text or "").split()).split()
    if not words:
        return [""]
    lines = []
    cur = words[0]
    for w in words[1:]:
        if len(cur) + 1 + len(w) <= max_chars:
            cur = f"{cur} {w}"
        else:
            lines.append(cur)
            cur = w
            if len(lines) >= max_lines:
                break
    if len(lines) < max_lines:
        lines.append(cur)
    elif words:
        joined = " ".join(words)
        covered = " ".join(lines)
        if len(joined) > len(covered):
            lines[-1] = ellipsis(lines[-1], max_chars)
    lines[-1] = ellipsis(lines[-1], max_chars)
    return lines[:max_lines]


def ellipsis(text, max_chars):
    cleaned = " ".join(str(text or "").split())
    if len(cleaned) <= max_chars:
        return cleaned
    if max_chars <= 3:
        return cleaned[:max_chars]
    return cleaned[: max_chars - 3].rstrip() + "..."


def esc(text, max_chars=None):
    val = ellipsis(text, max_chars) if max_chars else str(text or "")
    return html.escape(val, quote=True)


def _fmt_num(val):
    num = int(val or 0)
    if num >= 10000:
        return f"{num / 1000:.1f}k"
    return f"{num:,}"


def _fmt_bytes(num_bytes):
    b = float(num_bytes or 0)
    if b >= 1_000_000:
        return f"{b / 1_000_000:.2f} MB"
    if b >= 1_000:
        return f"{b / 1_000:.1f} KB"
    return f"{int(b)} B"


def _registration_ticks(width, height, color, offset=20):
    coords = [
        (offset, offset),
        (width - offset, offset),
        (offset, height - offset),
        (width - offset, height - offset),
    ]
    parts = []
    for cx, cy in coords:
        parts.append(
            f'<path d="M {cx - 5} {cy} L {cx + 5} {cy} M {cx} {cy - 5} L {cx} {cy + 5}" '
            f'stroke="{color}" stroke-width="1.2" stroke-linecap="round"/>'
        )
    return "\n  ".join(parts)


def _blueprint_frame(width, height, t, pattern_id, rx=14):
    return f'''<defs>
    <pattern id="{pattern_id}" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="0.9" fill="{t["grid"]}"/>
    </pattern>
  </defs>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="{rx}" fill="{t["bg"]}" stroke="{t["hairline"]}" stroke-width="1.5"/>
  <rect x="12" y="12" width="{width - 24}" height="{height - 24}" rx="{max(4, rx - 4)}" fill="url(#{pattern_id})"/>
  {_registration_ticks(width, height, t["hairline"])}'''


def render_hero_sdn(theme_name, profile, telemetry):
    t = THEMES[theme_name]
    node_label = esc(profile.get("node_label", "NODE // RIFATNSU701 · DHAKA, BD"), 36)
    display_name = esc(profile.get("display_name", "Rifat Khan"), 24)
    role = esc(profile.get("role", "Founder & CEO, OrionTech"), 38)
    tagline = esc(profile.get("tagline", "Cybersecurity · Networking · AI-Driven SDN"), 48)
    education = esc(profile.get("education", "BSc CSE · North South University"), 48)

    kpis = [
        ("REPOS", _fmt_num(telemetry.get("public_repos", 0))),
        ("STARS", _fmt_num(telemetry.get("total_stars", 0))),
        ("FOLLOWERS", _fmt_num(telemetry.get("followers", 0))),
    ]

    kpi_xml = []
    for idx, (label, val) in enumerate(kpis):
        kx = 36 + idx * 140
        kpi_xml.append(
            f'<rect x="{kx}" y="250" width="130" height="58" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<text x="{kx + 14}" y="270" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.08em" fill="{t["ink_muted"]}">{esc(label)}</text>'
            f'<text x="{kx + 14}" y="296" font-family="{SANS_FONT}" font-size="20" font-weight="700" fill="{t["ink_primary"]}">{esc(val)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 340" width="1200" height="340" role="img" aria-label="Rifat Khan Hero SDN Telemetry Banner">
  <style>
    .pulse-dot {{
      animation: nodePulse 3.2s ease-in-out infinite;
      transform-box: fill-box;
      transform-origin: center;
    }}
    .sdn-ring {{
      animation: sdnSpin 18s linear infinite;
      transform-box: fill-box;
      transform-origin: center;
    }}
    .of-dash {{
      stroke-dasharray: 5 5;
      animation: dashFlow 4s linear infinite;
    }}
    @keyframes nodePulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(0.78); }}
    }}
    @keyframes sdnSpin {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes dashFlow {{
      to {{ stroke-dashoffset: 40; }}
    }}
  </style>
  {_blueprint_frame(1200, 340, t, f"hero-grid-{theme_name}")}
  <line x1="472" y1="28" x2="472" y2="312" stroke="{t["hairline"]}" stroke-width="1" stroke-dasharray="3 4"/>

  <rect x="36" y="34" width="318" height="26" rx="13" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <circle class="pulse-dot" cx="52" cy="47" r="4" fill="{t["teal"]}"/>
  <text x="66" y="51" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.06em" fill="{t["ink_secondary"]}">{node_label}</text>

  <text x="36" y="114" font-family="{SANS_FONT}" font-size="40" font-weight="700" letter-spacing="-0.02em" fill="{t["ink_primary"]}">{display_name}</text>
  <text x="36" y="148" font-family="{SANS_FONT}" font-size="16.5" font-weight="600" fill="{t["teal"]}">{role}</text>
  <text x="36" y="178" font-family="{SANS_FONT}" font-size="13.5" font-weight="500" fill="{t["ink_secondary"]}">{tagline}</text>
  <text x="36" y="206" font-family="{MONO_FONT}" font-size="11.5" fill="{t["ink_muted"]}">{education}</text>

  <line x1="36" y1="232" x2="446" y2="232" stroke="{t["hairline"]}" stroke-width="1"/>
  {"".join(kpi_xml)}

  <text x="496" y="48" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">FABRIC // ZERO-TRUST PACKET &amp; SDN CONTROL PLANE</text>
  <rect x="1032" y="33" width="136" height="22" rx="4" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <circle class="pulse-dot" cx="1046" cy="44" r="3" fill="{t["verified"]}"/>
  <text x="1056" y="48" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.06em" fill="{t["verified"]}">POLICY: ENFORCED</text>

  <path d="M 560 157 L 1099 157" stroke="{t["hairline"]}" stroke-width="2" fill="none"/>
  <path d="M 560 157 L 1099 157" stroke="{t["teal"]}" stroke-width="1.2" stroke-opacity="0.35" fill="none"/>
  <path d="M 727 188 L 727 246" stroke="{t["crimson"]}" stroke-width="1.5" stroke-dasharray="4 4" fill="none"/>
  <path class="of-dash" d="M 900 111 C 900 84, 875 82, 845 82 L 760 82 C 735 82, 727 92, 727 126" stroke="{t["cobalt"]}" stroke-width="1.3" fill="none"/>
  <rect x="760" y="72" width="134" height="19" rx="9.5" fill="{t["bg"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <text x="827" y="85" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.5" letter-spacing="0.05em" fill="{t["cobalt"]}">OPENFLOW TELEMETRY</text>

  <g>
    <circle r="4" fill="{t["teal"]}">
      <animateMotion path="M 560 157 L 1099 157" dur="6s" begin="0s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="6s" begin="0s" repeatCount="indefinite"/>
    </circle>
    <circle r="4" fill="{t["teal"]}">
      <animateMotion path="M 560 157 L 1099 157" dur="6s" begin="2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="6s" begin="2s" repeatCount="indefinite"/>
    </circle>
    <circle r="4" fill="{t["cobalt"]}">
      <animateMotion path="M 560 157 L 1099 157" dur="6s" begin="4s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="6s" begin="4s" repeatCount="indefinite"/>
    </circle>
    <path d="M 0 -5 L 5 0 L 0 5 L -5 0 Z" fill="{t["crimson"]}">
      <animateMotion path="M 560 157 L 727 157 L 727 271" keyPoints="0;0.35;0.46;0.88;1" keyTimes="0;0.35;0.46;0.88;1" calcMode="linear" dur="8s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;1;1;0" keyTimes="0;0.08;0.46;0.88;1" dur="8s" repeatCount="indefinite"/>
    </path>
  </g>

  <rect x="502" y="126" width="116" height="62" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <circle cx="618" cy="157" r="3" fill="{t["teal"]}"/>
  <text x="560" y="150" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.06em" fill="{t["ink_muted"]}">01 // WAN</text>
  <text x="560" y="169" text-anchor="middle" font-family="{SANS_FONT}" font-size="12" font-weight="600" fill="{t["ink_primary"]}">INGRESS EDGE</text>

  <rect x="662" y="122" width="130" height="70" rx="10" fill="none" stroke="{t["crimson"]}" stroke-width="1.8" opacity="0">
    <animate attributeName="opacity" values="0;0;0.9;0.9;0" keyTimes="0;0.33;0.38;0.54;1" dur="8s" repeatCount="indefinite"/>
  </rect>
  <rect x="666" y="126" width="122" height="62" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <line x1="680" y1="133" x2="680" y2="181" stroke="{t["teal"]}" stroke-width="1.4" stroke-opacity="0.38">
    <animate attributeName="x1" values="676;778;676" dur="3.8s" repeatCount="indefinite"/>
    <animate attributeName="x2" values="676;778;676" dur="3.8s" repeatCount="indefinite"/>
  </line>
  <circle cx="666" cy="157" r="3" fill="{t["teal"]}"/>
  <circle cx="788" cy="157" r="3" fill="{t["teal"]}"/>
  <circle cx="727" cy="188" r="3" fill="{t["crimson"]}"/>
  <text x="727" y="150" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.06em" fill="{t["ink_muted"]}">02 // GATE</text>
  <text x="727" y="169" text-anchor="middle" font-family="{SANS_FONT}" font-size="12" font-weight="600" fill="{t["ink_primary"]}">DPI FIREWALL</text>

  <circle class="sdn-ring" cx="900" cy="157" r="46" fill="none" stroke="{t["cobalt"]}" stroke-width="1.4" stroke-dasharray="5 5"/>
  <polygon points="900,121 931,139 931,175 900,193 869,175 869,139" fill="{t["elevated"]}" stroke="{t["cobalt"]}" stroke-width="1.5"/>
  <circle cx="900" cy="157" r="10" fill="{t["cobalt_soft"]}" stroke="{t["cobalt"]}" stroke-width="1.2"/>
  <circle class="pulse-dot" cx="900" cy="157" r="4" fill="{t["cobalt"]}"/>
  <text x="900" y="218" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.06em" fill="{t["cobalt"]}">03 // AI-SDN</text>
  <text x="900" y="232" text-anchor="middle" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_primary"]}">CONTROLLER</text>

  <rect x="1036" y="126" width="126" height="62" rx="8" fill="{t["surface"]}" stroke="{t["verified"]}" stroke-width="1.2"/>
  <circle cx="1036" cy="157" r="3" fill="{t["verified"]}"/>
  <circle class="pulse-dot" cx="1146" cy="142" r="3" fill="{t["verified"]}"/>
  <text x="1099" y="150" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.06em" fill="{t["verified"]}">04 // VERIFIED</text>
  <text x="1099" y="169" text-anchor="middle" font-family="{SANS_FONT}" font-size="12" font-weight="600" fill="{t["ink_primary"]}">HARDENED CORE</text>

  <rect x="660" y="246" width="134" height="50" rx="8" fill="{t["surface"]}" stroke="{t["crimson"]}" stroke-width="1.2" stroke-dasharray="4 3"/>
  <circle cx="727" cy="246" r="3" fill="{t["crimson"]}"/>
  <text x="727" y="266" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="600" letter-spacing="0.06em" fill="{t["crimson"]}">THREAT SINK</text>
  <text x="727" y="283" text-anchor="middle" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_primary"]}">QUARANTINE DROP</text>
</svg>'''


def render_secops_pipeline(theme_name):
    t = THEMES[theme_name]
    stages = [
        ("01", "RECON & INGEST", "Telemetry · NetFlow", t["cobalt"]),
        ("02", "DPI & PARSE", "Packet Inspection", t["teal"]),
        ("03", "SIEM CORRELATE", "Anomaly Scoring", t["cobalt"]),
        ("04", "SDN CONTAIN", "Dynamic Shunt", t["crimson"]),
        ("05", "HARDEN & AUDIT", "Immutable Ledger", t["verified"]),
    ]

    cards = []
    for idx, (num, title, sub, accent) in enumerate(stages):
        sx = 32 + idx * 234
        sy = 52
        wave = []
        for b in range(4):
            bx = sx + 154 + b * 7
            bh = 8 + ((idx + b) % 3) * 5
            by = sy + 72 - bh
            dur = 1.8 + b * 0.35
            wave.append(
                f'<rect x="{bx}" y="{by}" width="4" height="{bh}" rx="1.5" fill="{accent}" opacity="0.75">'
                f'<animate attributeName="opacity" values="0.25;0.95;0.25" dur="{dur:.2f}s" repeatCount="indefinite"/>'
                f'</rect>'
            )
        cards.append(
            f'<rect x="{sx}" y="{sy}" width="196" height="86" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>'
            f'<rect x="{sx + 12}" y="{sy + 12}" width="26" height="18" rx="4" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<text x="{sx + 25}" y="{sy + 24.5}" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" fill="{accent}">{num}</text>'
            f'<text x="{sx + 14}" y="{sy + 50}" font-family="{SANS_FONT}" font-size="12.5" font-weight="700" fill="{t["ink_primary"]}">{esc(title, 20)}</text>'
            f'<text x="{sx + 14}" y="{sy + 68}" font-family="{MONO_FONT}" font-size="10" fill="{t["ink_muted"]}">{esc(sub, 20)}</text>'
            + "".join(wave)
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 220" width="1200" height="220" role="img" aria-label="Autonomous Threat Elimination Protocol">
  <style>
    .feedback-flow {{
      stroke-dasharray: 6 6;
      animation: fbDash 3.6s linear infinite;
    }}
    @keyframes fbDash {{
      to {{ stroke-dashoffset: -48; }}
    }}
  </style>
  {_blueprint_frame(1200, 220, t, f"secops-grid-{theme_name}", rx=12)}
  <text x="28" y="32" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 02 // AUTONOMOUS THREAT ELIMINATION PROTOCOL</text>
  <text x="1172" y="32" text-anchor="end" font-family="{MONO_FONT}" font-size="10" letter-spacing="0.06em" fill="{t["teal"]}">CLOSED-LOOP ENFORCEMENT</text>

  <path d="M 130 95 L 1066 95" stroke="{t["hairline"]}" stroke-width="2" fill="none"/>
  <path class="feedback-flow" d="M 832 138 C 832 178, 812 184, 780 184 L 182 184 C 150 184, 130 178, 130 138" stroke="{t["cobalt"]}" stroke-width="1.5" fill="none"/>
  <rect x="342" y="173" width="278" height="22" rx="11" fill="{t["bg"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <text x="481" y="187.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.06em" fill="{t["cobalt"]}">OPENFLOW RULE PUSH // POLICY FEEDBACK</text>

  <g>
    <circle r="4" fill="{t["teal"]}">
      <animateMotion path="M 130 95 L 1066 95" dur="5.4s" begin="0s" repeatCount="indefinite"/>
    </circle>
    <circle r="4" fill="{t["cobalt"]}">
      <animateMotion path="M 130 95 L 1066 95" dur="5.4s" begin="1.8s" repeatCount="indefinite"/>
    </circle>
    <circle r="4" fill="{t["teal"]}">
      <animateMotion path="M 130 95 L 1066 95" dur="5.4s" begin="3.6s" repeatCount="indefinite"/>
    </circle>
  </g>

  {"".join(cards)}
</svg>'''


def _arsenal_emblem(kind, cx, cy, color):
    if kind == "crosshair":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="3" fill="{color}"/>'
            f'<path d="M {cx - 14} {cy} L {cx - 6} {cy} M {cx + 6} {cy} L {cx + 14} {cy} '
            f'M {cx} {cy - 14} L {cx} {cy - 6} M {cx} {cy + 6} L {cx} {cy + 14}" '
            f'stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>'
        )
    if kind == "radar":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="12" fill="none" stroke="{color}" stroke-width="1.4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="6" fill="none" stroke="{color}" stroke-width="1.2" stroke-opacity="0.7"/>'
            f'<path d="M {cx} {cy} L {cx + 9} {cy - 7}" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{color}"/>'
        )
    if kind == "mesh":
        return (
            f'<path d="M {cx - 10} {cy - 8} L {cx + 10} {cy - 8} L {cx} {cy + 10} Z" fill="none" stroke="{color}" stroke-width="1.4"/>'
            f'<circle cx="{cx - 10}" cy="{cy - 8}" r="2.8" fill="{color}"/>'
            f'<circle cx="{cx + 10}" cy="{cy - 8}" r="2.8" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy + 10}" r="2.8" fill="{color}"/>'
        )
    return (
        f'<path d="M {cx} {cy - 12} L {cx + 10} {cy - 7} L {cx + 10} {cy + 2} '
        f'C {cx + 10} {cy + 8}, {cx} {cy + 12}, {cx} {cy + 12} '
        f'C {cx} {cy + 12}, {cx - 10} {cy + 8}, {cx - 10} {cy + 2} '
        f'L {cx - 10} {cy - 7} Z" fill="none" stroke="{color}" stroke-width="1.5"/>'
        f'<path d="M {cx - 4} {cy + 1} L {cx - 1} {cy + 4} L {cx + 5} {cy - 3}" '
        f'fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def render_security_arsenal(theme_name, profile):
    t = THEMES[theme_name]
    items = profile.get("security_arsenal") or []
    accent_map = {
        "crimson": t["crimson"],
        "teal": t["teal"],
        "cobalt": t["cobalt"],
        "verified": t["verified"],
    }

    cards = []
    for idx, item in enumerate(items[:4]):
        col = idx % 2
        row = idx // 2
        cx = 28 + col * 584
        cy = 48 + row * 84
        color = accent_map.get(item.get("accent"), t["teal"])
        emblem = _arsenal_emblem(item.get("emblem", "shield"), cx + 36, cy + 37, color)
        header = f"{item.get('code', f'0{idx + 1}')} // {item.get('title', '')}"
        delay = f"{idx * 0.7:.1f}s"
        cards.append(
            f'<rect x="{cx}" y="{cy}" width="560" height="74" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>'
            f'<rect x="{cx + 14}" y="{cy + 15}" width="44" height="44" rx="8" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'{emblem}'
            f'<text x="{cx + 74}" y="{cy + 31}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.06em" fill="{color}">{esc(header, 42)}</text>'
            f'<text x="{cx + 74}" y="{cy + 53}" font-family="{SANS_FONT}" font-size="13.5" font-weight="500" fill="{t["ink_primary"]}">{esc(item.get("tools", ""), 58)}</text>'
            f'<circle cx="{cx + 538}" cy="{cy + 22}" r="3.5" fill="{color}">'
            f'<animate attributeName="opacity" values="0.35;1;0.35" dur="3.4s" begin="{delay}" repeatCount="indefinite"/>'
            f'</circle>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 230" width="1200" height="230" role="img" aria-label="Cybersecurity and Network Defense Arsenal">
  {_blueprint_frame(1200, 230, t, f"arsenal-grid-{theme_name}", rx=12)}
  <text x="28" y="30" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">ARSENAL // CYBERSECURITY &amp; NETWORK DEFENSE MATRIX</text>
  <text x="1172" y="30" text-anchor="end" font-family="{MONO_FONT}" font-size="10" letter-spacing="0.06em" fill="{t["ink_muted"]}">4 ACTIVE DOMAINS</text>
  {"".join(cards)}
</svg>'''


def render_systems_bus(theme_name, featured_systems):
    t = THEMES[theme_name]
    systems = (featured_systems or [])[:4]
    if not systems:
        systems = [{"display_name": "NEST / AI-Driven SDN", "stack": "Python · OpenFlow · SDN"}]

    count = len(systems)
    total_span = 928
    gap = 18
    card_w = (total_span - gap * (count - 1)) // count

    nodes = []
    for idx, sys_item in enumerate(systems):
        sx = 36 + idx * (card_w + gap)
        tap_x = sx + card_w // 2
        name = esc(sys_item.get("display_name") or sys_item.get("repo") or "System", 26)
        stack = esc(sys_item.get("stack") or sys_item.get("primary_language") or "Production", 30)
        delay = f"{idx * 0.8:.1f}s"
        nodes.append(
            f'<line x1="{tap_x}" y1="112" x2="{tap_x}" y2="128" stroke="{t["hairline"]}" stroke-width="1.4"/>'
            f'<circle cx="{tap_x}" cy="128" r="3.5" fill="{t["teal"]}"/>'
            f'<rect x="{sx}" y="48" width="{card_w}" height="64" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>'
            f'<circle cx="{sx + card_w - 16}" cy="64" r="3" fill="{t["teal"]}">'
            f'<animate attributeName="opacity" values="0.3;1;0.3" dur="3s" begin="{delay}" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text x="{sx + 14}" y="72" font-family="{SANS_FONT}" font-size="13" font-weight="700" fill="{t["ink_primary"]}">{name}</text>'
            f'<text x="{sx + 14}" y="94" font-family="{MONO_FONT}" font-size="10" fill="{t["ink_muted"]}">{stack}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 160" width="1200" height="160" role="img" aria-label="Active Systems Telemetry Bus">
  {_blueprint_frame(1200, 160, t, f"sysbus-grid-{theme_name}", rx=12)}
  <text x="28" y="30" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 03 // ACTIVE SYSTEMS TELEMETRY BUS</text>

  <line x1="48" y1="128" x2="996" y2="128" stroke="{t["hairline"]}" stroke-width="2"/>
  <g>
    <circle r="3.8" fill="{t["teal"]}">
      <animateMotion path="M 48 128 L 996 128" dur="4.8s" begin="0s" repeatCount="indefinite"/>
    </circle>
    <circle r="3.8" fill="{t["cobalt"]}">
      <animateMotion path="M 48 128 L 996 128" dur="4.8s" begin="1.6s" repeatCount="indefinite"/>
    </circle>
    <circle r="3.8" fill="{t["teal"]}">
      <animateMotion path="M 48 128 L 996 128" dur="4.8s" begin="3.2s" repeatCount="indefinite"/>
    </circle>
  </g>

  {"".join(nodes)}

  <rect x="996" y="48" width="172" height="90" rx="8" fill="{t["surface"]}" stroke="{t["verified"]}" stroke-width="1.3"/>
  <circle cx="996" cy="128" r="3.5" fill="{t["verified"]}"/>
  <circle cx="1018" cy="70" r="4" fill="{t["verified"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="1030" y="74" font-family="{MONO_FONT}" font-size="10" font-weight="600" letter-spacing="0.06em" fill="{t["verified"]}">SYNC STATUS</text>
  <text x="1014" y="101" font-family="{SANS_FONT}" font-size="16" font-weight="700" fill="{t["ink_primary"]}">LIVE // AUTO</text>
  <text x="1014" y="122" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_muted"]}">GITHUB REST + GQL</text>
</svg>'''


def render_credential_ledger(theme_name, cert_count):
    t = THEMES[theme_name]
    bars = []
    for idx in range(8):
        bx = 1002 + idx * 18
        bh = 10 + ((idx * 7) % 14)
        by = 86 - bh
        dur = 2.0 + (idx % 4) * 0.45
        bars.append(
            f'<rect x="{bx}" y="{by}" width="8" height="{bh}" rx="1.5" fill="{t["teal"]}" opacity="0.75">'
            f'<animate attributeName="opacity" values="0.25;0.95;0.25" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 130" width="1200" height="130" role="img" aria-label="Cryptographic Credential Ledger Banner">
  {_blueprint_frame(1200, 130, t, f"cert-grid-{theme_name}", rx=12)}

  <rect x="34" y="25" width="80" height="80" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <polygon points="74,39 96,52 96,78 74,91 52,78 52,52" fill="{t["elevated"]}" stroke="{t["teal"]}" stroke-width="1.5"/>
  <circle cx="74" cy="65" r="9" fill="none" stroke="{t["cobalt"]}" stroke-width="1.4"/>
  <path d="M 70 65 L 73 68 L 79 61" fill="none" stroke="{t["verified"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="42" y1="34" x2="106" y2="34" stroke="{t["teal"]}" stroke-width="1.8" stroke-opacity="0.75">
    <animate attributeName="y1" values="34;96;34" dur="4.5s" repeatCount="indefinite"/>
    <animate attributeName="y2" values="34;96;34" dur="4.5s" repeatCount="indefinite"/>
  </line>

  <text x="136" y="42" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 04 // CRYPTOGRAPHIC CREDENTIAL LEDGER</text>
  <text x="136" y="72" font-family="{SANS_FONT}" font-size="22" font-weight="700" letter-spacing="-0.02em" fill="{t["ink_primary"]}">VERIFIED CREDENTIAL LEDGER // {int(cert_count):02d} RECORDS</text>
  <text x="136" y="96" font-family="{MONO_FONT}" font-size="10.5" fill="{t["ink_secondary"]}">INSPECTABLE VERIFICATION PROOFS · ISSUER &amp; CREDENTIAL ID INDEX</text>

  <rect x="976" y="25" width="192" height="80" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="1002" y="48" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.06em" fill="{t["verified"]}">INTEGRITY: VERIFIED</text>
  {"".join(bars)}
</svg>'''


def render_telemetry_console(theme_name, telemetry):
    t = THEMES[theme_name]
    kpis = [
        ("PUBLIC REPOS", _fmt_num(telemetry.get("public_repos", 0))),
        ("TOTAL STARS", _fmt_num(telemetry.get("total_stars", 0))),
        (telemetry.get("contributions_label", "CONTRIBUTIONS (1Y)"), _fmt_num(telemetry.get("contributions_1y", 0))),
        ("FOLLOWERS", _fmt_num(telemetry.get("followers", 0))),
    ]

    kpi_xml = []
    for idx, (label, val) in enumerate(kpis):
        kx = 32 + idx * 140
        kpi_xml.append(
            f'<rect x="{kx}" y="52" width="128" height="66" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<text x="{kx + 12}" y="72" font-family="{MONO_FONT}" font-size="9" letter-spacing="0.05em" fill="{t["ink_muted"]}">{esc(label, 18)}</text>'
            f'<text x="{kx + 12}" y="102" font-family="{SANS_FONT}" font-size="21" font-weight="700" fill="{t["ink_primary"]}">{esc(val)}</text>'
        )

    series = [int(v) for v in (telemetry.get("weekly_commits") or [0] * 18)]
    if len(series) < 2:
        series = [0, 0]
    max_val = max(series) if max(series) > 0 else 1
    avg_val = sum(series) / len(series)

    plot_x0, plot_x1 = 52, 560
    plot_y0, plot_y1 = 178, 272
    step_x = (plot_x1 - plot_x0) / (len(series) - 1)

    pts = []
    for idx, val in enumerate(series):
        px = plot_x0 + idx * step_x
        py = plot_y1 - ((val / max_val) * (plot_y1 - plot_y0))
        pts.append((round(px, 2), round(py, 2)))

    line_d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    area_d = f"{line_d} L {pts[-1][0]} {plot_y1} L {pts[0][0]} {plot_y1} Z"

    grid_lines = []
    for frac in (0.0, 0.5, 1.0):
        gy = round(plot_y0 + frac * (plot_y1 - plot_y0), 1)
        grid_lines.append(
            f'<line x1="{plot_x0}" y1="{gy}" x2="{plot_x1}" y2="{gy}" stroke="{t["grid"]}" stroke-width="1"/>'
        )

    langs = (telemetry.get("languages") or [])[:6]
    lang_rows = []
    for idx, lang in enumerate(langs):
        ry = 70 + idx * 38
        pct = float(lang.get("pct") or 0.0)
        bar_w = max(4.0, round((pct / 100.0) * 544.0, 1))
        color = lang.get("color") or t["teal"]
        lang_rows.append(
            f'<circle cx="630" cy="{ry - 4}" r="4.5" fill="{esc(color)}"/>'
            f'<text x="644" y="{ry}" font-family="{SANS_FONT}" font-size="12.5" font-weight="600" fill="{t["ink_primary"]}">{esc(lang["name"], 22)}</text>'
            f'<text x="1168" y="{ry}" text-anchor="end" font-family="{MONO_FONT}" font-size="11" fill="{t["ink_secondary"]}">{pct:.1f}%</text>'
            f'<rect x="624" y="{ry + 9}" width="544" height="7" rx="3.5" fill="{t["elevated"]}"/>'
            f'<rect class="bar-fill" x="624" y="{ry + 9}" width="{bar_w}" height="7" rx="3.5" fill="{esc(color)}"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-label="Unified Developer Telemetry and Language Fingerprint">
  <style>
    .spark-sweep {{
      stroke-dasharray: 900;
      stroke-dashoffset: 0;
      animation: sparkDraw 7s ease-in-out infinite;
    }}
    .bar-fill {{
      animation: barPulse 6s ease-in-out infinite;
    }}
    @keyframes sparkDraw {{
      0% {{ stroke-dashoffset: 900; opacity: 0.4; }}
      35%, 85% {{ stroke-dashoffset: 0; opacity: 1; }}
      100% {{ stroke-dashoffset: 0; opacity: 0.7; }}
    }}
    @keyframes barPulse {{
      0%, 100% {{ opacity: 0.92; }}
      50% {{ opacity: 1; }}
    }}
  </style>
  {_blueprint_frame(1200, 320, t, f"tele-grid-{theme_name}", rx=12)}
  <defs>
    <linearGradient id="spark-grad-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["teal"]}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0.0"/>
    </linearGradient>
  </defs>
  <line x1="600" y1="24" x2="600" y2="296" stroke="{t["hairline"]}" stroke-width="1" stroke-dasharray="3 4"/>

  <text x="32" y="36" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 05 // ENGINEERING TELEMETRY</text>
  <text x="580" y="36" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.05em" fill="{t["teal"]}">SOURCE: {esc(str(telemetry.get("source", "github")).upper())}</text>
  {"".join(kpi_xml)}

  <rect x="32" y="134" width="548" height="162" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <text x="48" y="156" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.06em" fill="{t["ink_muted"]}">COMMIT VELOCITY // {len(series)}W CADENCE</text>
  <text x="564" y="156" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_secondary"]}">PEAK: {max(series)} · AVG: {avg_val:.1f}/W</text>
  {"".join(grid_lines)}
  <path d="{area_d}" fill="url(#spark-grad-{theme_name})"/>
  <path class="spark-sweep" d="{line_d}" fill="none" stroke="{t["teal"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle r="4" fill="{t["cobalt"]}">
    <animateMotion path="{line_d}" dur="6.5s" repeatCount="indefinite"/>
  </circle>

  <text x="624" y="36" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">VERIFIED LANGUAGE FINGERPRINT</text>
  <text x="1168" y="36" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.05em" fill="{t["ink_muted"]}">EXCL. PROFILE REPO</text>
  {"".join(lang_rows)}
  <text x="624" y="298" font-family="{MONO_FONT}" font-size="9" letter-spacing="0.04em" fill="{t["ink_muted"]}">BYTE-WEIGHTED AGGREGATION ACROSS NON-FORK PUBLIC REPOSITORIES</text>
</svg>'''


def render_graph_placeholder(theme_name, title, subtitle, height=180):
    t = THEMES[theme_name]
    cells = []
    cols = 42
    rows = 5
    cell_size = 14
    gap = 6
    start_x = 180
    start_y = 58
    shades = [t["elevated"], t["teal_soft"], t["teal"], t["cobalt"]]
    for c in range(cols):
        for r in range(rows):
            level = (c * 3 + r * 5) % 7
            fill = shades[0] if level < 3 else shades[min(3, level - 2)]
            cx = start_x + c * (cell_size + gap)
            cy = start_y + r * (cell_size + gap)
            cells.append(f'<rect x="{cx}" y="{cy}" width="{cell_size}" height="{cell_size}" rx="2.5" fill="{fill}"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" width="1200" height="{height}" role="img" aria-label="{esc(title)}">
  {_blueprint_frame(1200, height, t, f"ph-grid-{theme_name}-{height}", rx=12)}
  <text x="32" y="34" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">{esc(title)}</text>
  <text x="1168" y="34" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" fill="{t["teal"]}">{esc(subtitle)}</text>
  {"".join(cells)}
</svg>'''


def render_skill_category_header(theme_name, category):
    t = THEMES[theme_name]
    accent_map = {
        "crimson": t["crimson"],
        "teal": t["teal"],
        "cobalt": t["cobalt"],
        "verified": t["verified"],
    }
    soft_map = {
        "crimson": t["crimson_soft"],
        "teal": t["teal_soft"],
        "cobalt": t["cobalt_soft"],
        "verified": t["teal_soft"],
    }
    accent_key = category.get("accent") or "teal"
    accent = accent_map.get(accent_key, t["teal"])
    soft = soft_map.get(accent_key, t["teal_soft"])
    code = esc(category.get("code") or "01", 4)
    title = esc(category.get("title") or "TECHNICAL STACK", 58)
    subtitle = esc(category.get("subtitle") or "VERIFIED PRODUCTION TOOLING", 74)
    tool_count = len(category.get("tools") or [])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 62" width="1200" height="62" role="img" aria-label="{title}">
  {_blueprint_frame(1200, 62, t, f"skhdr-{esc(category.get('cat_id', 'cat'))}-{theme_name}", rx=10)}
  <rect x="26" y="15" width="40" height="32" rx="6" fill="{soft}" stroke="{accent}" stroke-width="1.1"/>
  <text x="46" y="35" text-anchor="middle" font-family="{MONO_FONT}" font-size="12" font-weight="700" fill="{accent}">{code}</text>
  <text x="80" y="29" font-family="{MONO_FONT}" font-size="12" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">{title}</text>
  <text x="80" y="46" font-family="{SANS_FONT}" font-size="11.5" font-weight="500" fill="{t["ink_muted"]}">{subtitle}</text>
  <rect x="1032" y="19" width="140" height="24" rx="12" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <circle cx="1048" cy="31" r="3.2" fill="{accent}">
    <animate attributeName="opacity" values="0.35;1;0.35" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="1060" y="34.5" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.05em" fill="{accent}">{tool_count:02d} MODULES</text>
</svg>'''


def render_cta_portfolio(theme_name, profile):
    t = THEMES[theme_name]
    portfolio_url = (profile.get("links") or {}).get("portfolio") or "https://www.rifatkhan.tech/"
    domain = portfolio_url.replace("https://", "").replace("http://", "").rstrip("/")
    if domain.lower().startswith("www."):
        domain = domain[4:]
    domain = domain.upper()
    label = f"LAUNCH INTERACTIVE PORTFOLIO&#160;&#160;//&#160;&#160;{esc(domain, 28)}&#160;&#160;-&gt;"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 68" width="840" height="68" role="img" aria-label="Launch Interactive Portfolio at rifatkhan.tech">
  <defs>
    <pattern id="cta-grid-{theme_name}" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="1.2" cy="1.2" r="0.8" fill="{t["grid"]}"/>
    </pattern>
    <linearGradient id="cta-sheen-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["teal"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["teal"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["cobalt"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cta-clip-{theme_name}">
      <rect x="4" y="4" width="832" height="60" rx="11"/>
    </clipPath>
  </defs>
  <style>
    .cta-orbit-{theme_name} {{
      stroke-dasharray: 210 1580;
      animation: ctaOrbit 5.2s linear infinite;
    }}
    .cta-pulse-{theme_name} {{
      animation: ctaPulse 2.4s ease-in-out infinite;
    }}
    .cta-arrow-{theme_name} {{
      animation: ctaNudge 1.8s ease-in-out infinite;
    }}
    @keyframes ctaOrbit {{
      from {{ stroke-dashoffset: 0; }}
      to {{ stroke-dashoffset: -1790; }}
    }}
    @keyframes ctaPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.4; }}
    }}
    @keyframes ctaNudge {{
      0%, 100% {{ transform: translateX(0px); }}
      50% {{ transform: translateX(4px); }}
    }}
  </style>

  <rect x="2" y="2" width="836" height="64" rx="12" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.4"/>
  <rect x="6" y="6" width="828" height="56" rx="9" fill="url(#cta-grid-{theme_name})"/>
  <rect class="cta-orbit-{theme_name}" x="2" y="2" width="836" height="64" rx="12" fill="none" stroke="{t["teal"]}" stroke-width="2"/>

  <g clip-path="url(#cta-clip-{theme_name})">
    <rect x="-220" y="4" width="200" height="60" fill="url(#cta-sheen-{theme_name})" transform="skewX(-20)">
      <animate attributeName="x" from="-220" to="920" dur="4.2s" repeatCount="indefinite"/>
    </rect>
  </g>

  <path d="M 14 20 L 14 10 L 26 10 M 826 48 L 826 58 L 814 58" fill="none" stroke="{t["teal"]}" stroke-width="1.5" stroke-linecap="round"/>

  <circle class="cta-pulse-{theme_name}" cx="40" cy="34" r="4.5" fill="{t["verified"]}"/>
  <circle cx="40" cy="34" r="4.5" fill="none" stroke="{t["verified"]}" stroke-width="1.5">
    <animate attributeName="r" values="4.5;13" dur="2.1s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.9;0" dur="2.1s" repeatCount="indefinite"/>
  </circle>

  <rect x="58" y="22" width="60" height="24" rx="6" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="1"/>
  <text x="88" y="37.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.06em" fill="{t["teal"]}">ONLINE</text>

  <text x="444" y="39" text-anchor="middle" font-family="{MONO_FONT}" font-size="13.5" font-weight="700" letter-spacing="0.08em" fill="{t["ink_primary"]}">{label}</text>

  <g class="cta-arrow-{theme_name}">
    <rect x="764" y="21" width="54" height="26" rx="7" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>
    <path d="M 784 29 L 791 34 L 784 39 M 793 29 L 800 34 L 793 39" fill="none" stroke="{t["teal"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>'''


def _social_icon_svg(kind, color):
    if kind == "portfolio":
        return (
            f'<circle cx="24" cy="18" r="7.2" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<ellipse cx="24" cy="18" rx="3.4" ry="7.2" fill="none" stroke="{color}" stroke-width="1.2"/>'
            f'<line x1="17" y1="18" x2="31" y2="18" stroke="{color}" stroke-width="1.2"/>'
        )
    if kind == "linkedin":
        return (
            f'<g transform="translate(16.5,10.5) scale(0.625)" fill="{color}">'
            f'<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>'
            f'</g>'
        )
    if kind == "email":
        return (
            f'<rect x="16.5" y="12.5" width="15" height="11" rx="2" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<path d="M 17 13.5 L 24 18.8 L 31 13.5" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "github":
        return (
            f'<g transform="translate(16.5,10.5) scale(0.625)" fill="{color}">'
            f'<path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>'
            f'</g>'
        )
    if kind == "acm":
        return (
            f'<polygon points="24,10.5 31,14.5 31,21.5 24,25.5 17,21.5 17,14.5" fill="none" stroke="{color}" stroke-width="1.4"/>'
            f'<circle cx="24" cy="18" r="2.6" fill="{color}"/>'
        )
    return (
        f'<circle cx="24" cy="18" r="6.5" fill="none" stroke="{color}" stroke-width="1.5"/>'
        f'<circle cx="24" cy="18" r="2.4" fill="{color}"/>'
    )


def render_social_pill(theme_name, kind, label, accent_key="teal"):
    t = THEMES[theme_name]
    accent_map = {
        "teal": t["teal"],
        "cobalt": t["cobalt"],
        "verified": t["verified"],
        "crimson": t["crimson"],
        "amber": t["amber"],
    }
    soft_map = {
        "teal": t["teal_soft"],
        "cobalt": t["cobalt_soft"],
        "verified": t["verified_soft"],
        "crimson": t["crimson_soft"],
        "amber": t["amber_soft"],
    }
    accent = accent_map.get(accent_key, t["teal"])
    soft = soft_map.get(accent_key, t["teal_soft"])
    icon_svg = _social_icon_svg(kind, accent)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 156 36" width="156" height="36" role="img" aria-label="{esc(label)}">
  <rect x="1" y="1" width="154" height="34" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <rect x="1" y="7" width="3" height="22" rx="1.5" fill="{accent}"/>
  <rect x="11" y="6" width="26" height="24" rx="6" fill="{soft}" stroke="{accent}" stroke-width="0.9"/>
  {icon_svg}
  <text x="45" y="22" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">{esc(label, 14)}</text>
  <circle cx="143" cy="18" r="2.5" fill="{accent}">
    <animate attributeName="opacity" values="0.35;1;0.35" dur="2.8s" repeatCount="indefinite"/>
  </circle>
</svg>'''


def render_action_pill(theme_name, kind):
    t = THEMES[theme_name]
    is_live = kind == "live"
    accent = t["verified"] if is_live else t["cobalt"]
    soft = t["verified_soft"] if is_live else t["cobalt_soft"]
    label = "LIVE DEMO" if is_live else "SOURCE CODE"
    if is_live:
        icon = (
            f'<circle cx="18" cy="14" r="3" fill="{accent}">'
            f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.2s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    else:
        icon = (
            f'<g transform="translate(11,7) scale(0.583)" fill="{accent}">'
            f'<path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>'
            f'</g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 130 28" width="130" height="28" role="img" aria-label="{label}">
  <rect x="1" y="1" width="128" height="26" rx="7" fill="{soft}" stroke="{accent}" stroke-width="1"/>
  {icon}
  <text x="32" y="17.5" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.06em" fill="{accent}">{label}</text>
  <path d="M 114 11 L 118 14 L 114 17" fill="none" stroke="{accent}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''


def render_about_dossier(theme_name, profile):
    t = THEMES[theme_name]
    about = profile.get("about") or {}
    full_name = esc(profile.get("full_name") or profile.get("display_name") or "Rifat Khan", 32)
    role = esc(profile.get("role") or "Founder & CEO, OrionTech", 36)
    education = esc(about.get("academic") or profile.get("education") or "B.Sc. CSE — North South University", 72)
    exp_raw = str(about.get("experience") or "Founder & CEO @ OrionTech · Ex-Eng. Intern @ GAO Tek")
    lead_raw = str(about.get("leadership") or "Former Cadet Corporal — BNCC")
    if "Cadet Corporal" in lead_raw:
        lead_raw = "Ex-Cadet Corporal (BNCC)"
    exp_short = exp_raw.replace(" / GAO RFID Inc.", "").strip()
    role_summary = esc(f"{exp_short} · {lead_raw}", 84)
    summary_lines = wrap_lines(
        about.get("summary")
        or "Cybersecurity, networking, and full-stack software architect building closed-loop AI-Driven SDN defenses and hardened platforms.",
        84,
        max_lines=2,
    )

    domains = ["Cybersecurity & SOC", "SDN & Networking", "Full-Stack Systems", "Linux & Hardening"]
    domain_chips = []
    dx = 46
    for idx, dom in enumerate(domains):
        cw = 136 if idx < 2 else (142 if idx == 2 else 132)
        col = t["teal"] if idx % 2 == 0 else t["cobalt"]
        domain_chips.append(
            f'<rect x="{dx}" y="205" width="{cw}" height="24" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<circle cx="{dx + 12}" cy="217" r="2.8" fill="{col}"/>'
            f'<text x="{dx + 22}" y="220.5" font-family="{MONO_FONT}" font-size="9.2" font-weight="600" fill="{t["ink_secondary"]}">{esc(dom, 22)}</text>'
        )
        dx += cw + 10

    cap_metrics = [
        ("Cybersecurity & SOC", 95, t["teal"]),
        ("SDN & Networking", 92, t["cobalt"]),
        ("Full-Stack Engineering", 90, t["teal"]),
        ("AI / ML Automation", 86, t["verified"]),
    ]
    cap_bars = []
    track_w = 304
    for idx, (label, pct, col) in enumerate(cap_metrics):
        by = 91 + idx * 32
        fill_w = round((pct / 100.0) * track_w, 1)
        cap_bars.append(
            f'<text x="844" y="{by}" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_primary"]}">{esc(label, 28)}</text>'
            f'<text x="1148" y="{by}" text-anchor="end" font-family="{MONO_FONT}" font-size="10" font-weight="700" fill="{col}">{pct}%</text>'
            f'<rect x="844" y="{by + 7}" width="{track_w}" height="7" rx="3.5" fill="{t["elevated"]}"/>'
            f'<rect x="844" y="{by + 7}" width="{fill_w}" height="7" rx="3.5" fill="{col}">'
            f'<animate attributeName="width" values="18;{fill_w};{fill_w}" keyTimes="0;0.18;1" dur="8s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    rx, ry = 762, 149
    rings = [46, 31, 16]
    ring_xml = []
    for r in rings:
        pts = f"{rx},{ry - r} {rx + r},{ry} {rx},{ry + r} {rx - r},{ry}"
        ring_xml.append(f'<polygon points="{pts}" fill="none" stroke="{t["grid"]}" stroke-width="1"/>')
    poly_pts = f"{rx},{ry - 44} {rx + 42},{ry} {rx},{ry + 41} {rx - 39},{ry}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 260" width="1200" height="260" role="img" aria-label="About and Engineering Profile Dossier">
  <style>
    .node-dot-{theme_name} {{
      animation: dossierPulse 2.6s ease-in-out infinite;
    }}
    @keyframes dossierPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
  </style>
  {_blueprint_frame(1200, 260, t, f"about-grid-{theme_name}", rx=12)}
  <text x="28" y="31" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 01 // ABOUT &amp; ENGINEERING DOSSIER</text>
  <rect x="954" y="15" width="218" height="22" rx="11" fill="{t["verified_soft"]}" stroke="{t["verified"]}" stroke-width="1"/>
  <circle class="node-dot-{theme_name}" cx="969" cy="26" r="3.5" fill="{t["verified"]}"/>
  <text x="980" y="29.5" font-family="{MONO_FONT}" font-size="9" font-weight="700" letter-spacing="0.06em" fill="{t["verified"]}">NODE ONLINE // OPEN TO COLLAB</text>

  <!-- Left Column: Identity & Mission Dossier -->
  <rect x="28" y="46" width="636" height="196" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <rect x="28" y="60" width="3.5" height="168" rx="1.75" fill="{t["teal"]}"/>
  <text x="46" y="67" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.07em" fill="{t["teal"]}">IDENTITY // @RIFATNSU701</text>
  <text x="646" y="67" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_muted"]}">DHAKA, BANGLADESH</text>

  <text x="46" y="94" font-family="{SANS_FONT}" font-size="20" font-weight="700" fill="{t["ink_primary"]}">{full_name}</text>
  <text x="284" y="93" font-family="{MONO_FONT}" font-size="11" font-weight="700" fill="{t["cobalt"]}">// {role}</text>
  <line x1="46" y1="104" x2="646" y2="104" stroke="{t["hairline"]}" stroke-width="1"/>

  <rect x="46" y="112" width="78" height="18" rx="4" fill="{t["teal_soft"]}"/>
  <text x="85" y="124" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.5" font-weight="700" fill="{t["teal"]}">ACADEMIC</text>
  <text x="132" y="124.5" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_primary"]}">{education}</text>

  <rect x="46" y="135" width="78" height="18" rx="4" fill="{t["cobalt_soft"]}"/>
  <text x="85" y="147" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.5" font-weight="700" fill="{t["cobalt"]}">LEADERSHIP</text>
  <text x="132" y="147.5" font-family="{SANS_FONT}" font-size="11.5" font-weight="500" fill="{t["ink_secondary"]}">{role_summary}</text>

  <text x="46" y="172" font-family="{SANS_FONT}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(summary_lines[0])}</text>
  {f'<text x="46" y="189" font-family="{SANS_FONT}" font-size="11.8" fill="{t["ink_secondary"]}">{esc(summary_lines[1])}</text>' if len(summary_lines) > 1 else ''}
  {"".join(domain_chips)}

  <!-- Right Column: Capability Radar & Animated Meters -->
  <rect x="680" y="46" width="492" height="196" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="698" y="67" font-family="{MONO_FONT}" font-size="9.8" font-weight="700" letter-spacing="0.07em" fill="{t["cobalt"]}">CAPABILITY RADAR // ARCHITECTURAL PROFILE</text>
  <circle class="node-dot-{theme_name}" cx="1152" cy="63" r="3.5" fill="{t["teal"]}"/>
  <line x1="698" y1="77" x2="1154" y2="77" stroke="{t["hairline"]}" stroke-width="1"/>

  {"".join(ring_xml)}
  <line x1="{rx}" y1="{ry - 48}" x2="{rx}" y2="{ry + 48}" stroke="{t["hairline"]}" stroke-width="1"/>
  <line x1="{rx - 48}" y1="{ry}" x2="{rx + 48}" y2="{ry}" stroke="{t["hairline"]}" stroke-width="1"/>
  <polygon points="{poly_pts}" fill="{t["teal"]}" fill-opacity="0.22" stroke="{t["teal"]}" stroke-width="1.6"/>
  <circle cx="{rx}" cy="{ry - 44}" r="3" fill="{t["teal"]}"/>
  <circle cx="{rx + 42}" cy="{ry}" r="3" fill="{t["cobalt"]}"/>
  <circle cx="{rx}" cy="{ry + 41}" r="3" fill="{t["teal"]}"/>
  <circle cx="{rx - 39}" cy="{ry}" r="3" fill="{t["verified"]}"/>
  <text x="{rx}" y="{ry - 53}" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.5" font-weight="700" fill="{t["teal"]}">SEC</text>
  <text x="{rx + 56}" y="{ry + 3}" font-family="{MONO_FONT}" font-size="8.5" font-weight="700" fill="{t["cobalt"]}">SDN</text>
  <text x="{rx}" y="{ry + 61}" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.5" font-weight="700" fill="{t["teal"]}">DEV</text>
  <text x="{rx - 54}" y="{ry + 3}" text-anchor="end" font-family="{MONO_FONT}" font-size="8.5" font-weight="700" fill="{t["verified"]}">AI</text>

  {"".join(cap_bars)}
  <text x="698" y="229" font-family="{MONO_FONT}" font-size="8.8" fill="{t["ink_muted"]}">COMMS // rifat@rifatkhan.tech · linkedin.com/in/rifatcrs · profile.acm.org</text>
</svg>'''


def render_project_card(theme_name, index, item):
    t = THEMES[theme_name]
    accents = [t["teal"], t["cobalt"], t["verified"], t["amber"]]
    softs = [t["teal_soft"], t["cobalt_soft"], t["verified_soft"], t["amber_soft"]]
    accent = accents[(index - 1) % len(accents)]
    accent_soft = softs[(index - 1) % len(softs)]

    repo = item.get("repo") or "repository"
    username = item.get("username") or "RifatNSU701"
    display_name = item.get("display_name") or repo
    scope_lines = wrap_lines(item.get("scope") or "Production engineering repository.", 66, max_lines=2)
    demo_url = (item.get("demo_url") or "").strip()
    is_live = bool(demo_url)
    live_matched = bool(item.get("live_matched", True))
    stars = int(item.get("stars") or 0)
    forks = int(item.get("forks") or 0)
    pushed = (item.get("pushed") or "—").strip()
    primary_lang = (item.get("primary_language") or "").strip()
    if not primary_lang:
        first_stack = str(item.get("stack") or "Engineering").split("·")[0].strip()
        primary_lang = first_stack or "Systems"

    status_col = t["verified"] if is_live else t["cobalt"]
    status_soft = t["verified_soft"] if is_live else t["cobalt_soft"]
    status_label = "LIVE DEPLOYMENT" if is_live else "OPEN SOURCE"
    status_w = 132 if is_live else 112

    if pushed != "—":
        stamp_text = f"{forks}F · {pushed}" if forks > 0 else pushed
    elif is_live:
        stamp_text = "VERCEL LIVE"
    else:
        stamp_text = "ACTIVE"
    stamp_w = max(84, round(len(stamp_text) * 6.2 + 28))
    stamp_x = 562 - stamp_w

    star_text = str(stars) if live_matched else "APP"
    star_w = max(52, round(len(star_text) * 6.6 + 30))
    star_x = stamp_x - 8 - star_w

    tags = [part.strip() for part in str(item.get("stack") or "").split("·") if part.strip()][:4]
    chips_xml = []
    tx = 18.0
    for tag in tags:
        cw = max(54.0, round(len(tag) * 6.6 + 24.0, 1))
        rx = round(tx, 1)
        if rx + cw > 562.0:
            break
        chips_xml.append(
            f'<rect x="{rx}" y="149" width="{cw}" height="22" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<circle cx="{round(rx + 10.0, 1)}" cy="160" r="2.5" fill="{accent}"/>'
            f'<text x="{round(rx + 18.0, 1)}" y="163.5" font-family="{MONO_FONT}" font-size="9.2" font-weight="600" fill="{t["ink_secondary"]}">{esc(tag, 18)}</text>'
        )
        tx = round(rx + cw + 8.0, 1)

    begin_delay = f"{(index - 1) * 0.45:.2f}s"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 580 210" width="580" height="210" role="img" aria-label="{esc(display_name)} Project Card">
  <defs>
    <pattern id="proj-dots-{theme_name}-{index}" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="1.2" cy="1.2" r="0.8" fill="{t["grid"]}"/>
    </pattern>
    <linearGradient id="proj-scan-{theme_name}-{index}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="proj-clip-{theme_name}-{index}">
      <rect x="1" y="1" width="578" height="208" rx="12"/>
    </clipPath>
  </defs>

  <rect x="1" y="1" width="578" height="208" rx="12" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.3"/>
  <rect x="6" y="6" width="568" height="198" rx="9" fill="url(#proj-dots-{theme_name}-{index})"/>
  <rect x="1" y="18" width="3.5" height="174" rx="1.75" fill="{accent}"/>

  <g clip-path="url(#proj-clip-{theme_name}-{index})">
    <rect x="-180" y="1" width="180" height="3" fill="url(#proj-scan-{theme_name}-{index})">
      <animate attributeName="x" from="-180" to="580" dur="4.6s" begin="{begin_delay}" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Header Badges -->
  <rect x="18" y="16" width="{status_w}" height="22" rx="11" fill="{status_soft}" stroke="{status_col}" stroke-width="1"/>
  <circle cx="31" cy="27" r="3.2" fill="{status_col}"/>
  <circle cx="31" cy="27" r="3.2" fill="none" stroke="{status_col}" stroke-width="1.4">
    <animate attributeName="r" values="3.2;9" dur="2.2s" begin="{begin_delay}" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.9;0" dur="2.2s" begin="{begin_delay}" repeatCount="indefinite"/>
  </circle>
  <text x="43" y="30.5" font-family="{MONO_FONT}" font-size="8.8" font-weight="700" letter-spacing="0.06em" fill="{status_col}">{status_label}</text>

  <!-- Real Star Pill -->
  <rect x="{star_x}" y="16" width="{star_w}" height="22" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <polygon points="{star_x + 14},21 {star_x + 15.8},24.8 {star_x + 20},25.4 {star_x + 17},28.2 {star_x + 17.7},32.3 {star_x + 14},30.3 {star_x + 10.3},32.3 {star_x + 11},28.2 {star_x + 8},25.4 {star_x + 12.2},24.8" fill="{t["amber"]}"/>
  <text x="{star_x + 25}" y="30.5" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" fill="{t["ink_primary"]}">{esc(star_text, 6)}</text>

  <!-- Fork & Update Stamp Pill -->
  <rect x="{stamp_x}" y="16" width="{stamp_w}" height="22" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <circle cx="{stamp_x + 12}" cy="24" r="1.8" fill="{accent}"/>
  <circle cx="{stamp_x + 12}" cy="30" r="1.8" fill="{accent}"/>
  <path d="M {stamp_x + 12} 25.8 L {stamp_x + 12} 28.2 M {stamp_x + 12} 27 L {stamp_x + 16} 27" stroke="{accent}" stroke-width="1.2" fill="none"/>
  <text x="{stamp_x + 22}" y="30.5" font-family="{MONO_FONT}" font-size="9.2" font-weight="600" fill="{t["ink_secondary"]}">{esc(stamp_text, 16)}</text>

  <!-- Title & Repo Slug -->
  <text x="18" y="68" font-family="{SANS_FONT}" font-size="18.5" font-weight="700" letter-spacing="-0.01em" fill="{t["ink_primary"]}">{esc(display_name, 34)}</text>
  <text x="18" y="86" font-family="{MONO_FONT}" font-size="9.8" fill="{t["ink_muted"]}">{esc(f"{username}/{repo}", 46)}</text>

  <!-- Wrapped Architectural Summary -->
  <text x="18" y="110" font-family="{SANS_FONT}" font-size="12" fill="{t["ink_secondary"]}">{esc(scope_lines[0])}</text>
  {f'<text x="18" y="128" font-family="{SANS_FONT}" font-size="12" fill="{t["ink_secondary"]}">{esc(scope_lines[1])}</text>' if len(scope_lines) > 1 else ''}

  {"".join(chips_xml)}

  <line x1="18" y1="181" x2="562" y2="181" stroke="{t["grid"]}" stroke-width="1"/>
  <rect x="18" y="187" width="8" height="8" rx="2" fill="{accent_soft}" stroke="{accent}" stroke-width="1"/>
  <text x="32" y="194.5" font-family="{MONO_FONT}" font-size="9" font-weight="600" letter-spacing="0.05em" fill="{t["ink_muted"]}">PRIMARY // {esc(primary_lang.upper(), 16)}</text>
  <text x="562" y="194.5" text-anchor="end" font-family="{MONO_FONT}" font-size="9.2" font-weight="700" letter-spacing="0.05em" fill="{accent}">OPEN REPOSITORY -&gt;</text>
</svg>'''


def _cert_issuer_seal(issuer, cx, cy, accent):
    low = (issuer or "").lower()
    if "ibm" in low:
        bars = []
        for idx in range(5):
            by = cy - 11 + idx * 5
            bars.append(f'<rect x="{cx - 14}" y="{by}" width="28" height="2.4" rx="1" fill="{accent}"/>')
        return (
            f'<polygon points="{cx},{cy - 22} {cx + 19},{cy - 11} {cx + 19},{cy + 11} {cx},{cy + 22} {cx - 19},{cy + 11} {cx - 19},{cy - 11}" '
            f'fill="none" stroke="{accent}" stroke-width="1.3" stroke-opacity="0.55"/>'
            + "".join(bars)
        )
    if "cisco" in low:
        heights = [8, 13, 19, 24, 19, 13, 8]
        bars = []
        for idx, h in enumerate(heights):
            bx = cx - 15 + idx * 4.5
            by = cy - h / 2.0 + 2
            bars.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="2.4" height="{h}" rx="1.2" fill="{accent}"/>')
        return (
            f'<circle cx="{cx}" cy="{cy}" r="22" fill="none" stroke="{accent}" stroke-width="1.2" stroke-dasharray="4 3" stroke-opacity="0.65"/>'
            + "".join(bars)
        )
    return (
        f'<path d="M {cx} {cy - 20} L {cx + 16} {cy - 12} L {cx + 16} {cy + 2} '
        f'C {cx + 16} {cy + 12}, {cx} {cy + 20}, {cx} {cy + 20} '
        f'C {cx} {cy + 20}, {cx - 16} {cy + 12}, {cx - 16} {cy + 2} '
        f'L {cx - 16} {cy - 12} Z" fill="none" stroke="{accent}" stroke-width="1.5"/>'
        f'<path d="M {cx - 7} {cy + 4} L {cx - 7} {cy - 6} L {cx} {cy + 1} L {cx + 7} {cy - 6} L {cx + 7} {cy + 4}" '
        f'fill="none" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def render_cert_card(theme_name, index, cert):
    t = THEMES[theme_name]
    issuer = cert.get("issuer") or "Verified Issuer"
    title_lines = wrap_lines(cert.get("title") or "Verified Credential", 44, max_lines=2)
    cred_id = cert.get("credential_id") or "Verified"
    issued = cert.get("issued") or "Verified"
    status = str(cert.get("status") or "COMPLETED").upper()
    is_prog = "PROGRESS" in status

    if is_prog:
        accent = t["amber"]
        status_col = t["amber"]
        status_soft = t["amber_soft"]
        badge_text = "IN PROGRESS"
        bar_w = 36
    else:
        accent = t["cobalt"] if "ibm" in issuer.lower() else (t["verified"] if "michigan" in issuer.lower() else t["teal"])
        status_col = t["verified"]
        status_soft = t["verified_soft"]
        badge_text = "VERIFIED"
        bar_w = 78

    badge_w = 112 if is_prog else 94
    badge_x = 562 - badge_w
    dot_x = badge_x + 14
    txt_x = badge_x + 24
    seal_svg = _cert_issuer_seal(issuer, 52, 52, accent)
    begin_delay = f"{(index - 1) * 0.5:.2f}s"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 580 150" width="580" height="150" role="img" aria-label="{esc(cert.get('title', 'Certification Card'))}">
  <defs>
    <pattern id="cert-dots-{theme_name}-{index}" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="1.2" cy="1.2" r="0.8" fill="{t["grid"]}"/>
    </pattern>
    <linearGradient id="cert-holo-{theme_name}-{index}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["verified"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cert-clip-{theme_name}-{index}">
      <rect x="1" y="1" width="578" height="148" rx="12"/>
    </clipPath>
  </defs>

  <rect x="1" y="1" width="578" height="148" rx="12" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.3"/>
  <rect x="6" y="6" width="568" height="138" rx="9" fill="url(#cert-dots-{theme_name}-{index})"/>
  <rect x="1" y="16" width="3.5" height="118" rx="1.75" fill="{accent}"/>

  <!-- Holographic Verification Scanline -->
  <g clip-path="url(#cert-clip-{theme_name}-{index})">
    <rect x="-180" y="1" width="150" height="148" fill="url(#cert-holo-{theme_name}-{index})" transform="skewX(-22)">
      <animate attributeName="x" from="-180" to="680" dur="5.2s" begin="{begin_delay}" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Official Issuer Seal -->
  <rect x="18" y="18" width="68" height="68" rx="12" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1.1"/>
  {seal_svg}
  <line x1="23" y1="24" x2="81" y2="24" stroke="{accent}" stroke-width="1.4" stroke-opacity="0.55">
    <animate attributeName="y1" values="24;80;24" dur="4.2s" begin="{begin_delay}" repeatCount="indefinite"/>
    <animate attributeName="y2" values="24;80;24" dur="4.2s" begin="{begin_delay}" repeatCount="indefinite"/>
  </line>

  <!-- Top Row -->
  <text x="100" y="31" font-family="{MONO_FONT}" font-size="9.2" font-weight="700" letter-spacing="0.07em" fill="{t["ink_muted"]}">CERT {index:02d} // CREDENTIAL SEAL</text>
  <rect x="{badge_x}" y="16" width="{badge_w}" height="22" rx="11" fill="{status_soft}" stroke="{status_col}" stroke-width="1"/>
  <circle cx="{dot_x}" cy="27" r="3" fill="{status_col}">
    <animate attributeName="opacity" values="0.35;1;0.35" dur="2.4s" begin="{begin_delay}" repeatCount="indefinite"/>
  </circle>
  <text x="{txt_x}" y="30.5" font-family="{MONO_FONT}" font-size="8.8" font-weight="700" letter-spacing="0.06em" fill="{status_col}">{badge_text}</text>

  <!-- Credential Title -->
  <text x="100" y="54" font-family="{SANS_FONT}" font-size="15" font-weight="700" fill="{t["ink_primary"]}">{esc(title_lines[0])}</text>
  {f'<text x="100" y="72" font-family="{SANS_FONT}" font-size="15" font-weight="700" fill="{t["ink_primary"]}">{esc(title_lines[1])}</text>' if len(title_lines) > 1 else ''}

  <!-- Issuer & Date -->
  <text x="100" y="95" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_secondary"]}">{esc(issuer, 36)}</text>
  <text x="562" y="95" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" fill="{accent}">ISSUED: {esc(issued, 18)}</text>

  <!-- Cryptographic ID Bar -->
  <rect x="18" y="110" width="544" height="26" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <text x="28" y="126.5" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_muted"]}">ID // <tspan fill="{t["ink_primary"]}" font-weight="600">{esc(cred_id, 42)}</tspan></text>
  <rect x="472" y="120.5" width="78" height="5" rx="2.5" fill="{t["grid"]}"/>
  <rect x="472" y="120.5" width="{bar_w}" height="5" rx="2.5" fill="{status_col}"/>
</svg>'''


def render_analytics_contributions(theme_name, telemetry):
    t = THEMES[theme_name]
    source_raw = str(telemetry.get("source") or "github").lower()
    if source_raw == "graphql":
        source_badge = "LIVE GQL // 52W CALENDAR"
    elif source_raw == "rest":
        source_badge = "LIVE REST // HYBRID 52W"
    else:
        source_badge = "SNAPSHOT // FALLBACK"

    busiest = telemetry.get("busiest_day") or {}
    busiest_cnt = int(busiest.get("count") or 0)
    busiest_dt = str(busiest.get("date") or "—")
    cur_streak = int(telemetry.get("current_streak") or 0)
    long_streak = int(telemetry.get("longest_streak") or 0)
    total_stars = int(telemetry.get("total_stars") or 0)
    total_forks = int(telemetry.get("total_forks") or 0)
    public_repos = int(telemetry.get("public_repos") or 0)
    followers = int(telemetry.get("followers") or 0)
    contrib_1y = int(telemetry.get("contributions_1y") or 0)

    kpis = [
        ("TOTAL CONTRIBUTIONS (1Y)", _fmt_num(contrib_1y), f"PEAK DAY: {busiest_cnt} ({busiest_dt})", t["teal"]),
        ("CURRENT STREAK", f"{cur_streak} DAYS", "ACTIVE DAILY CADENCE", t["verified"]),
        ("LONGEST STREAK", f"{long_streak} DAYS", "52-WEEK RECORD RUN", t["cobalt"]),
        ("TOTAL STARS", _fmt_num(total_stars), f"{total_forks} FORKS ACROSS REPOS", t["amber"]),
        ("PUBLIC REPOS & FOLLOWERS", f"{public_repos} / {followers}", "REPOSITORIES · FOLLOWERS", t["teal"]),
    ]

    kpi_xml = []
    for idx, (label, val, sub, dot_col) in enumerate(kpis):
        kx = round(24.0 + idx * 233.5, 1)
        delay = f"{idx * 0.4:.1f}s"
        kpi_xml.append(
            f'<rect x="{kx}" y="46" width="218" height="66" rx="9" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.1"/>'
            f'<circle cx="{round(kx + 202, 1)}" cy="60" r="3" fill="{dot_col}">'
            f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.8s" begin="{delay}" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text x="{round(kx + 12, 1)}" y="64" font-family="{MONO_FONT}" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{t["ink_muted"]}">{esc(label, 25)}</text>'
            f'<text x="{round(kx + 12, 1)}" y="90" font-family="{SANS_FONT}" font-size="20" font-weight="700" fill="{t["ink_primary"]}">{esc(val, 16)}</text>'
            f'<text x="{round(kx + 12, 1)}" y="104" font-family="{MONO_FONT}" font-size="8.2" fill="{dot_col}">{esc(sub, 28)}</text>'
        )

    monthly = list(telemetry.get("monthly_contributions") or [])
    if len(monthly) < 12:
        abbrs = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        monthly = [{"label": abbrs[i], "count": 0} for i in range(12)]
    else:
        monthly = monthly[-12:]

    counts = [int(m.get("count") or 0) for m in monthly]
    max_m = max(counts) if max(counts) > 0 else 10
    y_top = max(10, int(math.ceil(max_m / 10.0) * 10))
    peak_idx = max(range(len(counts)), key=lambda i: counts[i])
    peak_label = monthly[peak_idx].get("label", "Dec")
    peak_val = counts[peak_idx]

    plot_x0, plot_x1 = 72, 720
    plot_y0, plot_y1 = 180, 356
    pts = []
    bars_xml = []
    nodes_xml = []
    xlabels_xml = []

    for idx, m in enumerate(monthly):
        px = round(98.0 + idx * 54.0, 1)
        val = int(m.get("count") or 0)
        frac = val / float(y_top)
        py = round(plot_y1 - frac * (plot_y1 - plot_y0), 1)
        bar_h = max(3.0, round(plot_y1 - py, 1))
        pts.append((px, py))

        bars_xml.append(
            f'<rect x="{round(px - 10, 1)}" y="{py}" width="20" height="{bar_h}" rx="3" fill="{t["cobalt"]}" fill-opacity="0.22"/>'
        )
        if idx == peak_idx:
            label_y = max(168.0, py - 10.0)
            nodes_xml.append(
                f'<circle cx="{px}" cy="{py}" r="5.5" fill="{t["teal"]}" stroke="{t["surface"]}" stroke-width="1.8"/>'
                f'<circle cx="{px}" cy="{py}" r="5.5" fill="none" stroke="{t["teal"]}" stroke-width="1.5">'
                f'<animate attributeName="r" values="5.5;13" dur="2.2s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.9;0" dur="2.2s" repeatCount="indefinite"/>'
                f'</circle>'
                f'<text x="{px}" y="{label_y}" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="700" fill="{t["teal"]}">{val}</text>'
            )
        else:
            nodes_xml.append(
                f'<circle cx="{px}" cy="{py}" r="3.4" fill="{t["teal"]}" stroke="{t["surface"]}" stroke-width="1.4"/>'
            )

        xlabels_xml.append(
            f'<text x="{px}" y="376" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.2" fill="{t["ink_muted"]}">{esc(m.get("label", ""), 4)}</text>'
        )

    line_d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    area_d = f"{line_d} L {pts[-1][0]} {plot_y1} L {pts[0][0]} {plot_y1} Z"

    y_grids = []
    for tick_val in (0, y_top // 2, y_top):
        gy = round(plot_y1 - (tick_val / float(y_top)) * (plot_y1 - plot_y0), 1)
        y_grids.append(
            f'<line x1="{plot_x0}" y1="{gy}" x2="{plot_x1}" y2="{gy}" stroke="{t["grid"]}" stroke-width="1" stroke-dasharray="3 4"/>'
            f'<text x="64" y="{round(gy + 3.5, 1)}" text-anchor="end" font-family="{MONO_FONT}" font-size="9" fill="{t["ink_muted"]}">{tick_val}</text>'
        )

    weekday = list(telemetry.get("weekday_distribution") or [])
    if len(weekday) != 7:
        names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        weekday = [{"day": names[i], "count": 0} for i in range(7)]
    wd_counts = [int(w.get("count") or 0) for w in weekday]
    max_wd = max(wd_counts) if max(wd_counts) > 0 else 1
    best_wd_idx = max(range(7), key=lambda i: wd_counts[i])
    best_wd_day = weekday[best_wd_idx].get("day", "Thu")

    wd_bars_xml = []
    for idx, w in enumerate(weekday):
        val = int(w.get("count") or 0)
        cx = 804 + idx * 54
        bh = max(4.0, round((val / float(max_wd)) * 56.0, 1))
        by = round(234.0 - bh, 1)
        col = t["teal"] if idx == best_wd_idx else t["cobalt"]
        wd_bars_xml.append(
            f'<rect x="{cx - 11}" y="178" width="22" height="56" rx="4" fill="{t["elevated"]}"/>'
            f'<rect x="{cx - 11}" y="{by}" width="22" height="{bh}" rx="4" fill="{col}">'
            f'<animate attributeName="opacity" values="0.82;1;0.82" dur="3.6s" begin="{idx * 0.25:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
            f'<text x="{cx}" y="{round(by - 5, 1)}" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.6" font-weight="700" fill="{t["ink_secondary"]}">{val}</text>'
            f'<text x="{cx}" y="251" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="600" fill="{t["ink_muted"]}">{esc(w.get("day", ""), 3)}</text>'
        )

    act = telemetry.get("activity_breakdown") or {}
    comp_items = [
        ("Commits", int(act.get("commits") or 0), t["teal"]),
        ("Pull Requests", int(act.get("prs") or 0), t["cobalt"]),
        ("Issues", int(act.get("issues") or 0), t["amber"]),
        ("Reviews", int(act.get("reviews") or 0), t["verified"]),
    ]
    total_act = sum(c for _, c, _ in comp_items)
    bar_total_w = 376.0
    seg_xml = []
    if total_act <= 0:
        seg_xml.append(f'<rect x="782" y="314" width="{bar_total_w}" height="14" fill="{t["elevated"]}"/>')
    else:
        non_zero = [(i, cnt) for i, (_, cnt, _) in enumerate(comp_items) if cnt > 0]
        raw_widths = [0.0] * 4
        for idx, cnt in non_zero:
            raw_widths[idx] = max(6.0, (cnt / float(total_act)) * bar_total_w)
        sum_w = sum(raw_widths)
        scale = bar_total_w / sum_w if sum_w > 0 else 1.0
        sx = 782.0
        for pos, (idx, _) in enumerate(non_zero):
            col = comp_items[idx][2]
            if pos == len(non_zero) - 1:
                sw = round(max(2.0, (782.0 + bar_total_w) - sx), 1)
            else:
                sw = round(raw_widths[idx] * scale, 1)
            seg_xml.append(f'<rect x="{round(sx, 1)}" y="314" width="{sw}" height="14" fill="{col}"/>')
            sx += sw

    legend_xml = []
    for idx, (label, cnt, col) in enumerate(comp_items):
        col_i = idx % 2
        row_i = idx // 2
        lx = 782 + col_i * 194
        ly = 352 + row_i * 26
        pct = (cnt / float(total_act) * 100.0) if total_act > 0 else 0.0
        legend_xml.append(
            f'<rect x="{lx}" y="{ly - 8}" width="9" height="9" rx="2.5" fill="{col}"/>'
            f'<text x="{lx + 15}" y="{ly}" font-family="{SANS_FONT}" font-size="11" font-weight="600" fill="{t["ink_primary"]}">{esc(label, 14)}</text>'
            f'<text x="{lx + 180}" y="{ly}" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_secondary"]}">{pct:.1f}% ({cnt})</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" width="1200" height="420" role="img" aria-label="Contribution Intelligence and Velocity Dashboard">
  <defs>
    <linearGradient id="area-grad-a-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["teal"]}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0.02"/>
    </linearGradient>
    <clipPath id="stack-clip-a-{theme_name}">
      <rect x="782" y="314" width="376" height="14" rx="7"/>
    </clipPath>
  </defs>
  <style>
    .line-draw-{theme_name} {{
      stroke-dasharray: 1200;
      stroke-dashoffset: 0;
      animation: drawLineA 7s ease-in-out infinite;
    }}
    @keyframes drawLineA {{
      0% {{ stroke-dashoffset: 1200; opacity: 0.45; }}
      30%, 88% {{ stroke-dashoffset: 0; opacity: 1; }}
      100% {{ stroke-dashoffset: 0; opacity: 0.78; }}
    }}
  </style>

  {_blueprint_frame(1200, 420, t, f"ana-a-grid-{theme_name}", rx=12)}
  <text x="24" y="31" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 05A // CONTRIBUTION INTELLIGENCE &amp; VELOCITY CONSOLE</text>
  <rect x="960" y="15" width="216" height="22" rx="11" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <circle cx="975" cy="26" r="3.2" fill="{t["verified"]}">
    <animate attributeName="opacity" values="0.35;1;0.35" dur="2.5s" repeatCount="indefinite"/>
  </circle>
  <text x="986" y="29.5" font-family="{MONO_FONT}" font-size="9" font-weight="700" letter-spacing="0.05em" fill="{t["verified"]}">{esc(source_badge, 24)}</text>

  {"".join(kpi_xml)}

  <!-- Left Large Chart: 12-Month Velocity -->
  <rect x="24" y="126" width="716" height="276" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="42" y="149" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">12-MONTH CONTRIBUTION VELOCITY // AREA &amp; BAR CADENCE</text>
  <rect x="576" y="135" width="146" height="20" rx="6" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="1"/>
  <text x="649" y="148.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="700" fill="{t["teal"]}">PEAK: {esc(peak_label.upper(), 4)} ({peak_val})</text>

  {"".join(y_grids)}
  {"".join(bars_xml)}
  <path d="{area_d}" fill="url(#area-grad-a-{theme_name})"/>
  <path class="line-draw-{theme_name}" d="{line_d}" fill="none" stroke="{t["teal"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  {"".join(nodes_xml)}
  <circle r="4.2" fill="{t["cobalt"]}">
    <animateMotion path="{line_d}" dur="7.2s" repeatCount="indefinite"/>
  </circle>
  {"".join(xlabels_xml)}

  <!-- Right Panel Top: Day-of-Week Histogram -->
  <rect x="764" y="126" width="412" height="140" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="782" y="148" font-family="{MONO_FONT}" font-size="9.8" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">WEEKDAY ACTIVITY // SUN–SAT</text>
  <text x="1158" y="148" text-anchor="end" font-family="{MONO_FONT}" font-size="9.2" font-weight="700" fill="{t["teal"]}">PEAK: {esc(best_wd_day.upper(), 4)}</text>
  {"".join(wd_bars_xml)}

  <!-- Right Panel Bottom: Activity Composition -->
  <rect x="764" y="278" width="412" height="124" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="782" y="300" font-family="{MONO_FONT}" font-size="9.8" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">ACTIVITY COMPOSITION</text>
  <text x="1158" y="300" text-anchor="end" font-family="{MONO_FONT}" font-size="9.2" font-weight="700" fill="{t["ink_muted"]}">{total_act:,} EVENTS</text>
  <g clip-path="url(#stack-clip-a-{theme_name})">
    {"".join(seg_xml)}
  </g>
  {"".join(legend_xml)}
</svg>'''


def render_analytics_languages(theme_name, telemetry):
    t = THEMES[theme_name]
    langs = list(telemetry.get("languages") or [])[:7]
    total_langs = int(telemetry.get("total_languages") or len(langs))
    total_bytes = int(telemetry.get("total_code_bytes") or sum(int(x.get("bytes") or 0) for x in langs))
    top_repos = list(telemetry.get("top_starred_repos") or [])[:5]
    if not top_repos:
        raw_repos = [r for r in (telemetry.get("repos") or []) if not r.get("archived")]
        raw_repos.sort(key=lambda r: (int(r.get("stars") or 0), int(r.get("forks") or 0)), reverse=True)
        top_repos = raw_repos[:5]

    radius = 82.0
    circumference = 2.0 * math.pi * radius
    cx, cy = 242.0, 198.0

    pct_sum = sum(float(l.get("pct") or 0.0) for l in langs)
    segments = [(l["name"], float(l.get("pct") or 0.0), l.get("color") or t["teal"]) for l in langs]
    if 0.0 < pct_sum < 99.6 and len(segments) > 0:
        segments.append(("Other", round(100.0 - pct_sum, 1), t["hairline"]))

    ring_arcs = []
    acc_pct = 0.0
    total_seg_pct = sum(p for _, p, _ in segments) or 100.0
    for idx, (name, pct, col) in enumerate(segments):
        frac = pct / total_seg_pct
        seg_len = frac * circumference
        draw_len = max(1.0, seg_len - (1.8 if len(segments) > 1 and seg_len > 4.0 else 0.0))
        offset = -(acc_pct / total_seg_pct) * circumference
        ring_arcs.append(
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{esc(col)}" stroke-width="26" '
            f'stroke-dasharray="{draw_len:.2f} {circumference:.2f}" stroke-dashoffset="{offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})"/>'
        )
        acc_pct += pct

    donut_legend = []
    for idx, lang in enumerate(langs[:4]):
        lx = 46 + (idx % 2) * 204
        ly = 326 + (idx // 2) * 18
        donut_legend.append(
            f'<circle cx="{lx}" cy="{ly - 3}" r="3.8" fill="{esc(lang.get("color") or t["teal"])}"/>'
            f'<text x="{lx + 10}" y="{ly}" font-family="{MONO_FONT}" font-size="9.2" fill="{t["ink_secondary"]}">{esc(lang["name"], 13)} · {float(lang.get("pct") or 0):.1f}%</text>'
        )

    lang_rows = []
    for idx, lang in enumerate(langs):
        ry = 98 + idx * 36
        pct = float(lang.get("pct") or 0.0)
        rcount = int(lang.get("repo_count") or 1)
        vol = _fmt_bytes(lang.get("bytes") or 0)
        col = lang.get("color") or t["teal"]
        bar_w = max(5.0, round((pct / 100.0) * 340.0, 1))
        meta = f"{rcount}R · {vol} · {pct:.1f}%"
        lang_rows.append(
            f'<circle cx="507" cy="{ry - 4}" r="4" fill="{esc(col)}"/>'
            f'<text x="518" y="{ry}" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_primary"]}">{esc(lang["name"], 14)}</text>'
            f'<text x="842" y="{ry}" text-anchor="end" font-family="{MONO_FONT}" font-size="9.2" fill="{t["ink_secondary"]}">{esc(meta, 24)}</text>'
            f'<rect x="502" y="{ry + 7}" width="340" height="6.5" rx="3.2" fill="{t["elevated"]}"/>'
            f'<rect x="502" y="{ry + 7}" width="{bar_w}" height="6.5" rx="3.2" fill="{esc(col)}">'
            f'<animate attributeName="width" values="2;{bar_w};{bar_w}" keyTimes="0;0.18;1" dur="8s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    max_stars = max([int(r.get("stars") or 0) for r in top_repos], default=1)
    if max_stars <= 0:
        max_stars = 1

    repo_rows = []
    for idx, r in enumerate(top_repos):
        ry = 102 + idx * 48
        stars = int(r.get("stars") or 0)
        lang_tag = r.get("primary_language") or "Systems"
        col = r.get("color") or t["teal"]
        bar_w = max(6.0, round((stars / float(max_stars)) * 176.0, 1)) if stars > 0 else 6.0
        repo_rows.append(
            f'<text x="902" y="{ry}" font-family="{SANS_FONT}" font-size="11.5" font-weight="700" fill="{t["ink_primary"]}">{esc(r.get("name", "Repo"), 22)}</text>'
            f'<polygon points="1132,{ry - 8.5} 1133.6,{ry - 5.2} 1137.2,{ry - 4.7} 1134.6,{ry - 2.2} 1135.2,{ry + 1.4} 1132,{ry - 0.3} 1128.8,{ry + 1.4} 1129.4,{ry - 2.2} 1126.8,{ry - 4.7} 1130.4,{ry - 5.2}" fill="{t["amber"]}"/>'
            f'<text x="1158" y="{ry}" text-anchor="end" font-family="{MONO_FONT}" font-size="10" font-weight="700" fill="{t["ink_primary"]}">{stars}</text>'
            f'<text x="902" y="{ry + 16}" font-family="{MONO_FONT}" font-size="9" fill="{t["ink_muted"]}">{esc(lang_tag, 11)}</text>'
            f'<rect x="982" y="{ry + 9}" width="176" height="7" rx="3.5" fill="{t["elevated"]}"/>'
            f'<rect x="982" y="{ry + 9}" width="{bar_w}" height="7" rx="3.5" fill="{esc(col)}">'
            f'<animate attributeName="width" values="2;{bar_w};{bar_w}" keyTimes="0;0.18;1" dur="8s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 380" width="1200" height="380" role="img" aria-label="Deep Language and Repository Fingerprint Dashboard">
  <style>
    .donut-spin-{theme_name} {{
      animation: donutReveal 1.2s ease-out 1;
      transform-box: fill-box;
      transform-origin: center;
    }}
    @keyframes donutReveal {{
      0% {{ opacity: 0.4; transform: scale(0.94); }}
      100% {{ opacity: 1; transform: scale(1); }}
    }}
  </style>
  {_blueprint_frame(1200, 380, t, f"ana-b-grid-{theme_name}", rx=12)}
  <text x="24" y="31" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 05B // DEEP LANGUAGE &amp; REPOSITORY FINGERPRINT</text>
  <rect x="954" y="15" width="222" height="22" rx="11" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <circle cx="969" cy="26" r="3" fill="{t["teal"]}"/>
  <text x="980" y="29.5" font-family="{MONO_FONT}" font-size="9" font-weight="700" letter-spacing="0.05em" fill="{t["teal"]}">NON-FORK CODEBASE INDEX</text>

  <!-- Left Panel: Animated Multi-Segment Donut -->
  <rect x="24" y="46" width="436" height="314" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="42" y="68" font-family="{MONO_FONT}" font-size="9.8" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">LINGUIST WEIGHT // TOP 7 LANGUAGES</text>
  <circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{t["elevated"]}" stroke-width="26"/>
  <g class="donut-spin-{theme_name}">
    {"".join(ring_arcs)}
  </g>
  <circle cx="{cx}" cy="{cy}" r="54" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>
  <text x="{cx}" y="{cy - 6}" text-anchor="middle" font-family="{SANS_FONT}" font-size="27" font-weight="700" fill="{t["ink_primary"]}">{total_langs}</text>
  <text x="{cx}" y="{cy + 13}" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.08em" fill="{t["teal"]}">LANGUAGES</text>
  <text x="{cx}" y="{cy + 29}" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.6" fill="{t["ink_muted"]}">{esc(_fmt_bytes(total_bytes), 12)} CODE</text>
  {"".join(donut_legend)}

  <!-- Middle Panel: Breakdown Matrix -->
  <rect x="484" y="46" width="376" height="314" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="502" y="68" font-family="{MONO_FONT}" font-size="9.8" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">LANGUAGE MATRIX</text>
  <text x="842" y="68" text-anchor="end" font-family="{MONO_FONT}" font-size="9" fill="{t["ink_muted"]}">REPOS · VOL · SHARE</text>
  {"".join(lang_rows)}

  <!-- Right Panel: Top Starred Repositories -->
  <rect x="884" y="46" width="292" height="314" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="902" y="68" font-family="{MONO_FONT}" font-size="9.8" font-weight="700" letter-spacing="0.06em" fill="{t["ink_primary"]}">TOP STARRED REPOS</text>
  <text x="1158" y="68" text-anchor="end" font-family="{MONO_FONT}" font-size="9" fill="{t["amber"]}">TOP 5 STARS</text>
  {"".join(repo_rows)}
</svg>'''
