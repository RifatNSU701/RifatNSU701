import html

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
        "teal_soft": "#CCFBF1",
        "cobalt_soft": "#DBEAFE",
        "crimson_soft": "#FEE2E2",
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
        "teal_soft": "#134E4A",
        "cobalt_soft": "#1E3A8A",
        "crimson_soft": "#450A0A",
    },
}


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
  <text x="28" y="32" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 01 // AUTONOMOUS THREAT ELIMINATION PROTOCOL</text>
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
  <text x="28" y="30" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 02 // ACTIVE SYSTEMS TELEMETRY BUS</text>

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

  <text x="136" y="42" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 03 // CRYPTOGRAPHIC CREDENTIAL LEDGER</text>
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

  <text x="32" y="36" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 04 // ENGINEERING TELEMETRY</text>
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
