import html
import math
import textwrap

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


def wrap_lines(text, max_chars, max_lines=2):
    cleaned = " ".join(str(text or "").split())
    if not cleaned:
        return [""]
    lines = textwrap.wrap(cleaned, width=max_chars, break_long_words=True, break_on_hyphens=False)
    if not lines:
        return [""]
    if len(lines) > max_lines:
        kept = lines[:max_lines]
        kept[-1] = ellipsis(kept[-1] + " " + " ".join(lines[max_lines:]), max_chars)
        return kept
    return lines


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


def render_cta_portfolio(theme_name, profile):
    t = THEMES[theme_name]
    portfolio_url = (profile.get("links") or {}).get("portfolio") or "https://www.rifatkhan.tech/"
    domain_label = portfolio_url.replace("https://", "").replace("http://", "").rstrip("/").upper()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 100" width="1200" height="100" role="img" aria-label="Launch Interactive Portfolio Command Button">
  <defs>
    <pattern id="cta-dots-{theme_name}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="0.85" fill="{t["grid"]}"/>
    </pattern>
    <linearGradient id="cta-sheen-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["teal"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["teal"]}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["cobalt"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cta-clip-{theme_name}">
      <rect x="110" y="10" width="980" height="80" rx="12"/>
    </clipPath>
  </defs>
  <style>
    .cta-border-scan {{
      stroke-dasharray: 280 1840;
      animation: borderOrbit 5.6s linear infinite;
    }}
    .cta-chevron {{
      animation: chevronNudge 1.8s ease-in-out infinite;
    }}
    @keyframes borderOrbit {{
      from {{ stroke-dashoffset: 0; }}
      to {{ stroke-dashoffset: -2120; }}
    }}
    @keyframes chevronNudge {{
      0%, 100% {{ transform: translateX(0px); opacity: 0.78; }}
      50% {{ transform: translateX(5px); opacity: 1; }}
    }}
  </style>

  <rect x="110" y="10" width="980" height="80" rx="12" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.4"/>
  <rect x="114" y="14" width="972" height="72" rx="10" fill="url(#cta-dots-{theme_name})"/>
  <rect class="cta-border-scan" x="110" y="10" width="980" height="80" rx="12" fill="none" stroke="{t["teal"]}" stroke-width="2"/>

  <g clip-path="url(#cta-clip-{theme_name})">
    <rect x="-260" y="10" width="240" height="80" fill="url(#cta-sheen-{theme_name})" transform="skewX(-18)">
      <animate attributeName="x" from="-260" to="1180" dur="4.4s" repeatCount="indefinite"/>
    </rect>
  </g>

  <path d="M 124 26 L 124 18 L 136 18 M 1076 74 L 1076 82 L 1064 82" fill="none" stroke="{t["teal"]}" stroke-width="1.6" stroke-linecap="round"/>

  <circle cx="164" cy="50" r="5" fill="{t["verified"]}"/>
  <circle cx="164" cy="50" r="5" fill="none" stroke="{t["verified"]}" stroke-width="1.8">
    <animate attributeName="r" values="5;14" dur="2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.9;0" dur="2s" repeatCount="indefinite"/>
  </circle>

  <text x="196" y="42" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.11em" fill="{t["teal"]}">COMMAND // INTERACTIVE PORTFOLIO &amp; ARCHITECTURE PORTAL</text>
  <text x="196" y="66" font-family="{SANS_FONT}" font-size="19" font-weight="700" letter-spacing="-0.01em" fill="{t["ink_primary"]}">Launch {esc(domain_label, 34)} — Systems, Security Labs &amp; Advisory</text>

  <g class="cta-chevron">
    <rect x="926" y="31" width="138" height="38" rx="8" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="1.2"/>
    <text x="995" y="54" text-anchor="middle" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="0.08em" fill="{t["teal"]}">INITIALIZE &gt;&gt;</text>
  </g>
</svg>'''


def render_about_dossier(theme_name, profile):
    t = THEMES[theme_name]
    about = profile.get("about") or {}
    links = profile.get("links") or {}
    full_name_raw = profile.get("full_name") or profile.get("display_name") or "Rifat Khan"
    role_raw = profile.get("role") or "Founder & CEO, OrionTech"
    full_name = esc(full_name_raw, 30)
    role = esc(role_raw, 36)
    academic = esc(about.get("academic") or profile.get("education") or "B.Sc. CSE — North South University", 74)
    experience = esc(about.get("experience") or "Founder & CEO @ OrionTech", 74)
    leadership = esc(about.get("leadership") or "Cadet Corporal — BNCC", 74)
    focus_items = (about.get("focus") or [])[:4]
    mission_steps = (about.get("mission_pipeline") or ["Networking", "NetSec", "SecOps", "Threat Intel", "Automation"])[:5]

    focus_cards = []
    for idx, item in enumerate(focus_items):
        col = idx % 2
        row = idx // 2
        fx = 48 + col * 292
        fy = 240 + row * 42
        accent = t["teal"] if idx % 2 == 0 else t["cobalt"]
        focus_cards.append(
            f'<rect x="{fx}" y="{fy}" width="280" height="32" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<circle cx="{fx + 14}" cy="{fy + 16}" r="3" fill="{accent}"/>'
            f'<text x="{fx + 26}" y="{fy + 20}" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_primary"]}">{esc(item, 36)}</text>'
        )

    term_lines = [
        ("$ identity", f"{full_name_raw} · @RifatNSU701", t["teal"]),
        ("$ role", role_raw, t["ink_primary"]),
        ("$ portfolio", (links.get("portfolio") or "https://www.rifatkhan.tech/").replace("https://", "").rstrip("/"), t["cobalt"]),
        ("$ linkedin", "linkedin.com/in/rifatcrs", t["cobalt"]),
        ("$ acm", "profile.acm.org", t["ink_secondary"]),
        ("$ email", "rifat@rifatkhan.tech · rifat@northsouth.edu", t["ink_primary"]),
        ("$ skype", "join.skype.com/invite/yKwGii0HjADf", t["ink_secondary"]),
    ]
    term_xml = []
    for idx, (cmd, val, col) in enumerate(term_lines):
        ty = 116 + idx * 24
        term_xml.append(
            f'<text x="688" y="{ty}" font-family="{MONO_FONT}" font-size="10" font-weight="600" fill="{t["ink_muted"]}">{esc(cmd, 14)}</text>'
            f'<text x="782" y="{ty}" font-family="{MONO_FONT}" font-size="10" fill="{col}">{esc(val, 52)}</text>'
        )

    pipeline_xml = []
    px_start = 684
    pw = 88
    pgap = 10
    for idx, label in enumerate(mission_steps):
        px = px_start + idx * (pw + pgap)
        is_core = idx == 2
        stroke = t["teal"] if is_core else t["hairline"]
        txt_col = t["teal"] if is_core else t["ink_secondary"]
        pipeline_xml.append(
            f'<rect x="{px}" y="302" width="{pw}" height="24" rx="5" fill="{t["elevated"]}" stroke="{stroke}" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="317.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.2" font-weight="600" fill="{txt_col}">{esc(label, 14)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 364" width="1200" height="364" role="img" aria-label="About and Engineering Profile Dossier">
  <style>
    .term-blink {{
      animation: termBlink 1.2s step-end infinite;
    }}
    .status-glow {{
      animation: statusPulse 2.8s ease-in-out infinite;
    }}
    @keyframes termBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.15; }}
    }}
    @keyframes statusPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
  </style>
  {_blueprint_frame(1200, 364, t, f"about-grid-{theme_name}", rx=12)}
  <text x="28" y="32" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 01 // ABOUT &amp; ENGINEERING PROFILE DOSSIER</text>
  <rect x="974" y="16" width="198" height="22" rx="11" fill="{t["verified_soft"]}" stroke="{t["verified"]}" stroke-width="1"/>
  <circle class="status-glow" cx="989" cy="27" r="3.5" fill="{t["verified"]}"/>
  <text x="1000" y="30.5" font-family="{MONO_FONT}" font-size="9" font-weight="700" letter-spacing="0.06em" fill="{t["verified"]}">OPEN FOR COLLABORATION</text>

  <!-- Left Dossier Card -->
  <rect x="28" y="48" width="616" height="292" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <text x="48" y="74" font-family="{MONO_FONT}" font-size="10" font-weight="600" letter-spacing="0.08em" fill="{t["teal"]}">01 // IDENTITY, ACADEMICS &amp; LEADERSHIP</text>
  <text x="48" y="104" font-family="{SANS_FONT}" font-size="22" font-weight="700" fill="{t["ink_primary"]}">{full_name}</text>
  <text x="312" y="103" font-family="{MONO_FONT}" font-size="11.5" font-weight="600" fill="{t["cobalt"]}">// {role}</text>

  <line x1="48" y1="118" x2="624" y2="118" stroke="{t["hairline"]}" stroke-width="1"/>

  <rect x="48" y="130" width="90" height="20" rx="4" fill="{t["teal_soft"]}"/>
  <text x="93" y="143.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="700" fill="{t["teal"]}">ACADEMIC</text>
  <text x="148" y="144" font-family="{SANS_FONT}" font-size="11.5" font-weight="500" fill="{t["ink_primary"]}">{academic}</text>

  <rect x="48" y="158" width="90" height="20" rx="4" fill="{t["cobalt_soft"]}"/>
  <text x="93" y="171.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="700" fill="{t["cobalt"]}">EXPERIENCE</text>
  <text x="148" y="172" font-family="{SANS_FONT}" font-size="11.5" font-weight="500" fill="{t["ink_primary"]}">{experience}</text>

  <rect x="48" y="186" width="90" height="20" rx="4" fill="{t["verified_soft"]}"/>
  <text x="93" y="199.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="700" fill="{t["verified"]}">LEADERSHIP</text>
  <text x="148" y="200" font-family="{SANS_FONT}" font-size="11.5" font-weight="500" fill="{t["ink_primary"]}">{leadership}</text>

  <text x="48" y="228" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.07em" fill="{t["ink_muted"]}">ACTIVE ENGINEERING &amp; RESEARCH FOCUS</text>
  {"".join(focus_cards)}

  <!-- Right Collaboration & Terminal Card -->
  <rect x="664" y="48" width="508" height="292" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <rect x="664" y="48" width="508" height="36" rx="10" fill="{t["elevated"]}"/>
  <rect x="664" y="72" width="508" height="12" fill="{t["elevated"]}"/>
  <line x1="664" y1="84" x2="1172" y2="84" stroke="{t["hairline"]}" stroke-width="1"/>
  <circle cx="686" cy="66" r="4.5" fill="{t["crimson"]}"/>
  <circle cx="702" cy="66" r="4.5" fill="{t["amber"]}"/>
  <circle cx="718" cy="66" r="4.5" fill="{t["verified"]}"/>
  <text x="738" y="70" font-family="{MONO_FONT}" font-size="10" font-weight="600" letter-spacing="0.06em" fill="{t["ink_secondary"]}">COLLABORATION TERMINAL // DHAKA, BD</text>
  <rect class="term-blink" x="1142" y="59" width="8" height="14" rx="1.5" fill="{t["teal"]}"/>

  {"".join(term_xml)}

  <line x1="684" y1="286" x2="1152" y2="286" stroke="{t["hairline"]}" stroke-width="1"/>
  <line x1="728" y1="314" x2="1108" y2="314" stroke="{t["teal"]}" stroke-width="1.2" stroke-opacity="0.4"/>
  <circle r="2.8" fill="{t["teal"]}">
    <animateMotion path="M 728 314 L 1108 314" dur="4.2s" repeatCount="indefinite"/>
  </circle>
  {"".join(pipeline_xml)}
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


def _domain_icon(kind, cx, cy, color):
    if kind == "code":
        return (
            f'<path d="M {cx - 5} {cy - 5} L {cx - 10} {cy} L {cx - 5} {cy + 5} '
            f'M {cx + 5} {cy - 5} L {cx + 10} {cy} L {cx + 5} {cy + 5} '
            f'M {cx + 2} {cy - 7} L {cx - 2} {cy + 7}" '
            f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "layers":
        return (
            f'<polygon points="{cx},{cy - 8} {cx + 10},{cy - 3} {cx},{cy + 2} {cx - 10},{cy - 3}" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<path d="M {cx - 10} {cy + 2} L {cx} {cy + 7} L {cx + 10} {cy + 2}" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "database":
        return (
            f'<ellipse cx="{cx}" cy="{cy - 5}" rx="8.5" ry="3.2" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<path d="M {cx - 8.5} {cy - 5} L {cx - 8.5} {cy + 5} C {cx - 8.5} {cy + 7.5}, {cx + 8.5} {cy + 7.5}, {cx + 8.5} {cy + 5} L {cx + 8.5} {cy - 5}" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<path d="M {cx - 8.5} {cy} C {cx - 8.5} {cy + 2.5}, {cx + 8.5} {cy + 2.5}, {cx + 8.5} {cy}" fill="none" stroke="{color}" stroke-width="1.3"/>'
        )
    return (
        f'<path d="M {cx - 5} {cy + 6} L {cx + 6} {cy + 6} A 4.2 4.2 0 0 0 {cx + 6} {cy - 2} '
        f'A 5.5 5.5 0 0 0 {cx - 4.5} {cy - 3} A 4.5 4.5 0 0 0 {cx - 5} {cy + 6} Z" '
        f'fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"/>'
    )


def render_fullstack_matrix(theme_name, profile):
    t = THEMES[theme_name]
    layers = (profile.get("tech_stack") or [])[:4]
    accent_map = {
        "crimson": t["crimson"],
        "teal": t["teal"],
        "cobalt": t["cobalt"],
        "verified": t["verified"],
    }

    total_skills = sum(len(item.get("technologies") or []) for item in layers)
    cards = []

    for idx, item in enumerate(layers):
        col = idx % 2
        row = idx // 2
        cx = 28 + col * 580
        cy = 50 + row * 172
        cw = 564
        ch = 158
        color = accent_map.get(item.get("accent"), t["teal"])
        code = item.get("code") or f"0{idx + 1}"
        title = f"{code} // {str(item.get('layer', '')).upper()}"
        icon = _domain_icon(item.get("icon", "code"), cx + 32, cy + 29, color)

        techs = item.get("technologies") or []
        cols_per_row = 3 if len(techs) <= 6 else 4
        inner_w = cw - 32
        tile_gap = 10
        tile_w = (inner_w - tile_gap * (cols_per_row - 1)) / cols_per_row
        tile_h = 34

        tiles = []
        for t_idx, tech in enumerate(techs[:8]):
            tc = t_idx % cols_per_row
            tr = t_idx // cols_per_row
            tx = cx + 16 + tc * (tile_w + tile_gap)
            ty = cy + 62 + tr * (tile_h + 10)
            label_text = str(tech)
            if len(label_text) > 19:
                label_text = label_text.replace("Android ", "")
            font_sz = 10.5 if len(label_text) >= 14 else 11.5
            delay = f"{(idx * 0.4 + t_idx * 0.22):.2f}s"
            tiles.append(
                f'<rect x="{tx:.1f}" y="{ty}" width="{tile_w:.1f}" height="{tile_h}" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
                f'<circle cx="{tx + 12:.1f}" cy="{ty + tile_h / 2:.1f}" r="2.8" fill="{color}">'
                f'<animate attributeName="opacity" values="0.4;1;0.4" dur="3.6s" begin="{delay}" repeatCount="indefinite"/>'
                f'</circle>'
                f'<text x="{tx + 22:.1f}" y="{ty + 21}" font-family="{SANS_FONT}" font-size="{font_sz}" font-weight="600" fill="{t["ink_primary"]}">{esc(label_text, 22)}</text>'
            )

        cards.append(
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>'
            f'<rect x="{cx + 16}" y="{cy + 14}" width="32" height="30" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'{icon}'
            f'<text x="{cx + 58}" y="{cy + 33}" font-family="{MONO_FONT}" font-size="11" font-weight="700" letter-spacing="0.06em" fill="{color}">{esc(title, 36)}</text>'
            f'<text x="{cx + cw - 16}" y="{cy + 33}" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_muted"]}">{len(techs)} MODULES</text>'
            f'<line x1="{cx + 16}" y1="{cy + 52}" x2="{cx + cw - 16}" y2="{cy + 52}" stroke="{t["hairline"]}" stroke-width="1"/>'
            + "".join(tiles)
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 398" width="1200" height="398" role="img" aria-label="Full-Stack Engineering Skill Architecture Matrix">
  {_blueprint_frame(1200, 398, t, f"matrix-grid-{theme_name}", rx=12)}
  <text x="28" y="31" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">STACK // FULL-STACK, DATA, AI &amp; CLOUD SKILL ARCHITECTURE</text>
  <text x="1172" y="31" text-anchor="end" font-family="{MONO_FONT}" font-size="10" letter-spacing="0.06em" fill="{t["teal"]}">{total_skills} VERIFIED TECHNOLOGIES</text>
  {"".join(cards)}
</svg>'''


def render_projects_grid(theme_name, project_rows):
    t = THEMES[theme_name]
    systems = (project_rows or [])[:4]
    accents = [t["teal"], t["cobalt"], t["verified"], t["amber"]]

    cards = []
    for idx, sys_item in enumerate(systems):
        col = idx % 2
        row = idx // 2
        cx = 28 + col * 580
        cy = 52 + row * 174
        cw = 564
        ch = 160
        accent = accents[idx % len(accents)]
        status = str(sys_item.get("status") or "ACTIVE").upper()
        status_col = t["verified"] if "LIVE" in status or "ACTIVE" in status else (t["cobalt"] if "OPEN" in status else t["amber"])
        stars = int(sys_item.get("stars") or 0)
        pushed = sys_item.get("pushed") or "—"
        title = sys_item.get("display_name") or sys_item.get("repo") or "System"
        repo_slug = f"RifatNSU701/{sys_item.get('repo', '')}"
        scope_lines = wrap_lines(sys_item.get("scope") or "Production engineering repository", 74, max_lines=2)

        tags = [part.strip() for part in str(sys_item.get("stack") or "").split("·") if part.strip()][:4]
        tag_xml = []
        tx = cx + 18
        for tag in tags:
            tw = max(46, len(tag) * 6.8 + 18)
            if tx + tw > cx + cw - 150:
                break
            tag_xml.append(
                f'<rect x="{tx:.1f}" y="{cy + 120}" width="{tw:.1f}" height="22" rx="5" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
                f'<text x="{tx + tw / 2:.1f}" y="{cy + 134.5}" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" fill="{t["ink_secondary"]}">{esc(tag, 18)}</text>'
            )
            tx += tw + 8

        demo_url = (sys_item.get("demo_url") or "").strip()
        if demo_url:
            link_hint = demo_url.replace("https://", "").replace("http://", "").rstrip("/")
        elif pushed != "—":
            link_hint = f"PUSH: {pushed}"
        else:
            link_hint = "PRIVATE // PORTFOLIO"
        delay = f"{idx * 0.65:.2f}s"

        cards.append(
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>'
            f'<rect x="{cx}" y="{cy + 14}" width="3.5" height="{ch - 28}" rx="1.75" fill="{accent}"/>'
            f'<circle cx="{cx + 24}" cy="{cy + 26}" r="3.5" fill="{status_col}">'
            f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.8s" begin="{delay}" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text x="{cx + 35}" y="{cy + 29.5}" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.06em" fill="{status_col}">{esc(status, 18)}</text>'
            f'<text x="{cx + 150}" y="{cy + 29.5}" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_muted"]}">{esc(repo_slug, 38)}</text>'
            f'<rect x="{cx + cw - 148}" y="{cy + 15}" width="64" height="22" rx="5" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<text x="{cx + cw - 116}" y="{cy + 29.5}" text-anchor="middle" font-family="{MONO_FONT}" font-size="10" font-weight="700" fill="{t["amber"]}">* {stars}</text>'
            f'<rect x="{cx + cw - 78}" y="{cy + 15}" width="62" height="22" rx="5" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<text x="{cx + cw - 47}" y="{cy + 29.5}" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.2" fill="{t["ink_secondary"]}">{esc(pushed if pushed != "—" else "PRIV", 10)}</text>'
            f'<text x="{cx + 18}" y="{cy + 58}" font-family="{SANS_FONT}" font-size="16.5" font-weight="700" fill="{t["ink_primary"]}">{esc(title, 34)}</text>'
            f'<text x="{cx + 18}" y="{cy + 81}" font-family="{SANS_FONT}" font-size="12" fill="{t["ink_secondary"]}">{esc(scope_lines[0])}</text>'
            + (f'<text x="{cx + 18}" y="{cy + 98}" font-family="{SANS_FONT}" font-size="12" fill="{t["ink_secondary"]}">{esc(scope_lines[1])}</text>' if len(scope_lines) > 1 else "")
            + "".join(tag_xml)
            + f'<text x="{cx + cw - 18}" y="{cy + 134.5}" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" fill="{accent}">{esc(link_hint, 28)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 404" width="1200" height="404" role="img" aria-label="Active Production Systems Cards Grid">
  {_blueprint_frame(1200, 404, t, f"proj-grid-{theme_name}", rx=12)}
  <text x="28" y="32" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 03 // ACTIVE PRODUCTION SYSTEMS &amp; DEPLOYMENTS</text>
  <rect x="996" y="16" width="176" height="22" rx="11" fill="{t["surface"]}" stroke="{t["verified"]}" stroke-width="1"/>
  <circle cx="1011" cy="27" r="3.5" fill="{t["verified"]}">
    <animate attributeName="opacity" values="1;0.3;1" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="1022" y="30.5" font-family="{MONO_FONT}" font-size="9" font-weight="700" letter-spacing="0.06em" fill="{t["verified"]}">LIVE SYNC // GITHUB API</text>
  {"".join(cards)}
</svg>'''


def render_cert_cards(theme_name, certifications):
    t = THEMES[theme_name]
    certs = certifications or []
    accent_map = {
        "teal": t["teal"],
        "cobalt": t["cobalt"],
        "crimson": t["crimson"],
        "verified": t["verified"],
        "amber": t["amber"],
    }
    soft_map = {
        "teal": t["teal_soft"],
        "cobalt": t["cobalt_soft"],
        "crimson": t["crimson_soft"],
        "verified": t["verified_soft"],
        "amber": t["amber_soft"],
    }

    completed_count = sum(1 for c in certs if str(c.get("status", "COMPLETED")).upper() == "COMPLETED")
    in_progress_count = max(0, len(certs) - completed_count)

    cols = 3
    rows = max(1, math.ceil(len(certs) / cols))
    card_w = 368
    card_h = 172
    gap_x = 20
    gap_y = 18
    top_y = 92
    height = top_y + rows * card_h + (rows - 1) * gap_y + 24

    cards_xml = []
    for idx, cert in enumerate(certs):
        col = idx % cols
        row = idx // cols
        cx = 28 + col * (card_w + gap_x)
        cy = top_y + row * (card_h + gap_y)
        ak = cert.get("accent") or "teal"
        color = accent_map.get(ak, t["teal"])
        soft = soft_map.get(ak, t["teal_soft"])
        badge = esc(cert.get("badge") or f"C{idx + 1}", 6)
        status = str(cert.get("status") or "COMPLETED").upper()
        is_prog = "PROGRESS" in status
        status_col = t["amber"] if is_prog else t["verified"]
        status_soft = t["amber_soft"] if is_prog else t["verified_soft"]
        title_lines = wrap_lines(cert.get("title") or "Verified Credential", 32, max_lines=2)
        issuer = esc(cert.get("issuer") or "Issuer", 36)
        cred_id = esc(cert.get("credential_id") or "Verified", 38)
        issued = esc(cert.get("issued") or "Verified", 20)
        bar_w = 110 if is_prog else 332
        delay = f"{idx * 0.55:.2f}s"

        cards_xml.append(
            f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>'
            f'<rect x="{cx + 16}" y="{cy + 14}" width="48" height="48" rx="10" fill="{soft}" stroke="{color}" stroke-width="1.2"/>'
            f'<text x="{cx + 40}" y="{cy + 43}" text-anchor="middle" font-family="{MONO_FONT}" font-size="12" font-weight="800" fill="{color}">{badge}</text>'
            f'<text x="{cx + 76}" y="{cy + 27}" font-family="{MONO_FONT}" font-size="9.2" font-weight="600" letter-spacing="0.08em" fill="{t["ink_muted"]}">CREDENTIAL {idx + 1:02d}</text>'
            f'<rect x="{cx + card_w - 114}" y="{cy + 14}" width="98" height="20" rx="10" fill="{status_soft}" stroke="{status_col}" stroke-width="1"/>'
            f'<circle cx="{cx + card_w - 101}" cy="{cy + 24}" r="3" fill="{status_col}">'
            f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.6s" begin="{delay}" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text x="{cx + card_w - 92}" y="{cy + 27.5}" font-family="{MONO_FONT}" font-size="8.2" font-weight="700" fill="{status_col}">{esc(status, 14)}</text>'
            f'<text x="{cx + 76}" y="{cy + 47}" font-family="{SANS_FONT}" font-size="13.5" font-weight="700" fill="{t["ink_primary"]}">{esc(title_lines[0])}</text>'
            + (f'<text x="{cx + 76}" y="{cy + 63}" font-family="{SANS_FONT}" font-size="13.5" font-weight="700" fill="{t["ink_primary"]}">{esc(title_lines[1])}</text>' if len(title_lines) > 1 else "")
            + f'<text x="{cx + 16}" y="{cy + 88}" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{t["ink_secondary"]}">{issuer}</text>'
            f'<text x="{cx + card_w - 16}" y="{cy + 88}" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{color}">{issued}</text>'
            f'<rect x="{cx + 16}" y="{cy + 100}" width="{card_w - 32}" height="28" rx="6" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
            f'<text x="{cx + 26}" y="{cy + 117.5}" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_muted"]}">ID // <tspan fill="{t["ink_primary"]}" font-weight="600">{cred_id}</tspan></text>'
            f'<rect x="{cx + 18}" y="{cy + 144}" width="332" height="5" rx="2.5" fill="{t["elevated"]}"/>'
            f'<rect x="{cx + 18}" y="{cy + 144}" width="{bar_w}" height="5" rx="2.5" fill="{color}"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" width="1200" height="{height}" role="img" aria-label="Verified Credentials and Certifications Showcase">
  {_blueprint_frame(1200, height, t, f"certs-grid-{theme_name}", rx=12)}
  <text x="28" y="34" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 04 // CRYPTOGRAPHIC CREDENTIAL LEDGER</text>
  <text x="28" y="64" font-family="{SANS_FONT}" font-size="22" font-weight="700" letter-spacing="-0.02em" fill="{t["ink_primary"]}">Verified Credentials &amp; Security Certifications ({len(certs):02d} Records)</text>
  <rect x="884" y="24" width="288" height="40" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.2"/>
  <circle cx="904" cy="44" r="4" fill="{t["verified"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <text x="918" y="48" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="0.05em" fill="{t["verified"]}">{completed_count} COMPLETED · {in_progress_count} IN PROGRESS</text>
  {"".join(cards_xml)}
</svg>'''


def render_telemetry_console(theme_name, telemetry):
    t = THEMES[theme_name]
    height = 576

    total_commits = telemetry.get("total_commits") or telemetry.get("contributions_1y") or 0
    if telemetry.get("streak_available"):
        streak_label = "STREAK (CUR / MAX)"
        streak_val = f"{int(telemetry.get('current_streak') or 0)}d / {int(telemetry.get('longest_streak') or 0)}d"
    else:
        streak_label = "ACTIVE WEEKS"
        streak_val = f"{int(telemetry.get('active_weeks') or 0)} / {len(telemetry.get('weekly_commits') or [])}W"

    kpis = [
        ("TOTAL COMMITS", _fmt_num(total_commits), t["teal"]),
        (streak_label, streak_val, t["verified"]),
        ("PUBLIC REPOS", _fmt_num(telemetry.get("public_repos", 0)), t["cobalt"]),
        ("TOTAL STARS", _fmt_num(telemetry.get("total_stars", 0)), t["amber"]),
        ("FOLLOWERS", _fmt_num(telemetry.get("followers", 0)), t["ink_primary"]),
    ]

    kpi_xml = []
    kpi_w = 217
    kpi_gap = 14
    for idx, (label, val, accent) in enumerate(kpis):
        kx = 28 + idx * (kpi_w + kpi_gap)
        kpi_xml.append(
            f'<rect x="{kx}" y="48" width="{kpi_w}" height="64" rx="8" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.1"/>'
            f'<rect x="{kx}" y="58" width="3" height="44" rx="1.5" fill="{accent}"/>'
            f'<text x="{kx + 14}" y="68" font-family="{MONO_FONT}" font-size="9.2" letter-spacing="0.06em" fill="{t["ink_muted"]}">{esc(label, 20)}</text>'
            f'<text x="{kx + 14}" y="97" font-family="{SANS_FONT}" font-size="21" font-weight="700" fill="{t["ink_primary"]}">{esc(val, 16)}</text>'
        )

    # Full-width Commit Velocity Area Chart
    series = [int(v) for v in (telemetry.get("weekly_commits") or [0] * 18)]
    if len(series) < 2:
        series = [0, 0]
    max_val = max(series) if max(series) > 0 else 1
    avg_val = sum(series) / len(series)
    peak_idx = series.index(max(series))

    plot_x0, plot_x1 = 68, 1146
    plot_y0, plot_y1 = 166, 266
    step_x = (plot_x1 - plot_x0) / (len(series) - 1)

    pts = []
    for idx, val in enumerate(series):
        px = plot_x0 + idx * step_x
        py = plot_y1 - ((val / max_val) * (plot_y1 - plot_y0))
        pts.append((round(px, 2), round(py, 2)))

    line_d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    area_d = f"{line_d} L {pts[-1][0]} {plot_y1} L {pts[0][0]} {plot_y1} Z"

    grid_lines = []
    for frac, tick_val in ((0.0, max_val), (0.5, max_val / 2.0), (1.0, 0)):
        gy = round(plot_y0 + frac * (plot_y1 - plot_y0), 1)
        grid_lines.append(
            f'<line x1="{plot_x0}" y1="{gy}" x2="{plot_x1}" y2="{gy}" stroke="{t["grid"]}" stroke-width="1" stroke-dasharray="4 4"/>'
            f'<text x="{plot_x0 - 8}" y="{gy + 3.5}" text-anchor="end" font-family="{MONO_FONT}" font-size="8.5" fill="{t["ink_muted"]}">{int(round(tick_val))}</text>'
        )

    peak_x, peak_y = pts[peak_idx]
    badge_x = min(max(peak_x - 38, plot_x0), plot_x1 - 76)
    badge_y = max(peak_y - 24, 148)

    # Row 2 Left: Animated Donut Chart + Detailed Language Breakdown
    langs = (telemetry.get("languages") or [])[:6]
    donut_cx, donut_cy, donut_r = 148, 434, 62
    circumference = 2.0 * math.pi * donut_r
    donut_segments = []
    offset_acc = 0.0
    for idx, lang in enumerate(langs):
        pct = max(0.0, float(lang.get("pct") or 0.0))
        seg_len = (pct / 100.0) * circumference
        if seg_len < 1.0:
            continue
        color = esc(lang.get("color") or t["teal"])
        donut_segments.append(
            f'<circle cx="{donut_cx}" cy="{donut_cy}" r="{donut_r}" fill="none" '
            f'stroke="{color}" stroke-width="18" '
            f'stroke-dasharray="{seg_len:.2f} {circumference:.2f}" '
            f'stroke-dashoffset="{-offset_acc:.2f}" '
            f'transform="rotate(-90 {donut_cx} {donut_cy})">'
            f'<animate attributeName="stroke-opacity" values="0.78;1;0.78" dur="{3.2 + idx * 0.4:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
        offset_acc += seg_len

    top_lang_name = langs[0]["name"] if langs else "N/A"
    top_lang_pct = f"{float(langs[0]['pct']):.1f}%" if langs else "0%"

    lang_rows = []
    for idx, lang in enumerate(langs):
        ry = 358 + idx * 30
        pct = float(lang.get("pct") or 0.0)
        rc = int(lang.get("repo_count") or 1)
        bar_w = max(4.0, round((pct / 100.0) * 356.0, 1))
        color = esc(lang.get("color") or t["teal"])
        repo_word = "repo" if rc == 1 else "repos"
        lang_rows.append(
            f'<circle cx="268" cy="{ry - 4}" r="4" fill="{color}"/>'
            f'<text x="280" y="{ry}" font-family="{SANS_FONT}" font-size="12" font-weight="600" fill="{t["ink_primary"]}">{esc(lang["name"], 18)}</text>'
            f'<text x="454" y="{ry}" font-family="{MONO_FONT}" font-size="9.5" fill="{t["ink_muted"]}">{rc} {repo_word}</text>'
            f'<text x="618" y="{ry}" text-anchor="end" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" fill="{t["ink_secondary"]}">{pct:.1f}%</text>'
            f'<rect x="262" y="{ry + 6}" width="356" height="5" rx="2.5" fill="{t["elevated"]}"/>'
            f'<rect class="bar-fill" x="262" y="{ry + 6}" width="{bar_w}" height="5" rx="2.5" fill="{color}"/>'
        )

    # Row 2 Right: Activity Distribution Breakdown
    commits_cnt = int(total_commits)
    prs_cnt = int(telemetry.get("pull_requests") or 0)
    issues_cnt = int(telemetry.get("issues_opened") or 0)
    active_repos_cnt = int(telemetry.get("active_repos") or telemetry.get("public_repos") or 0)

    act_items = [
        ("01 // COMMITS", commits_cnt, t["teal"]),
        ("02 // PULL REQUESTS", prs_cnt, t["cobalt"]),
        ("03 // ISSUES OPENED", issues_cnt, t["crimson"]),
        ("04 // ACTIVE REPOS", active_repos_cnt, t["verified"]),
    ]
    act_max = max([x[1] for x in act_items] + [1])
    act_total = sum(x[1] for x in act_items) or 1

    act_rows = []
    for idx, (label, cnt, color) in enumerate(act_items):
        ay = 358 + idx * 44
        share = (cnt / act_total) * 100.0
        bar_w = 0.0 if cnt == 0 else max(8.0, round((cnt / act_max) * 462.0, 1))
        act_rows.append(
            f'<text x="688" y="{ay}" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="0.05em" fill="{color}">{esc(label, 22)}</text>'
            f'<text x="1150" y="{ay}" text-anchor="end" font-family="{MONO_FONT}" font-size="11" font-weight="700" fill="{t["ink_primary"]}">{cnt:,} <tspan fill="{t["ink_muted"]}" font-weight="500">({share:.1f}%)</tspan></text>'
            f'<rect x="688" y="{ay + 9}" width="462" height="10" rx="5" fill="{t["elevated"]}" stroke="{t["hairline"]}" stroke-width="0.8"/>'
            + (f'<rect class="bar-fill" x="688" y="{ay + 9}" width="{bar_w}" height="10" rx="5" fill="{color}"/>' if bar_w > 0 else "")
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" width="1200" height="{height}" role="img" aria-label="Deep Language and Contribution Analytics Dashboard">
  <style>
    .spark-sweep {{
      stroke-dasharray: 1400;
      stroke-dashoffset: 0;
      animation: sparkDraw 7s ease-in-out infinite;
    }}
    .bar-fill {{
      animation: barPulse 5.5s ease-in-out infinite;
    }}
    @keyframes sparkDraw {{
      0% {{ stroke-dashoffset: 1400; opacity: 0.45; }}
      30%, 88% {{ stroke-dashoffset: 0; opacity: 1; }}
      100% {{ stroke-dashoffset: 0; opacity: 0.72; }}
    }}
    @keyframes barPulse {{
      0%, 100% {{ opacity: 0.88; }}
      50% {{ opacity: 1; }}
    }}
  </style>
  {_blueprint_frame(1200, height, t, f"tele-grid-{theme_name}", rx=12)}
  <defs>
    <linearGradient id="spark-grad-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["teal"]}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0.0"/>
    </linearGradient>
  </defs>

  <text x="28" y="32" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.07em" fill="{t["ink_muted"]}">§ 05 // DEEP LANGUAGE &amp; CONTRIBUTION ANALYTICS</text>
  <text x="1172" y="32" text-anchor="end" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.06em" fill="{t["teal"]}">SOURCE: {esc(str(telemetry.get("source", "github")).upper())} // LIVE TELEMETRY</text>

  {"".join(kpi_xml)}

  <!-- Row 1 Full-Width Commit Velocity Chart -->
  <rect x="28" y="124" width="1144" height="164" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.1"/>
  <text x="46" y="146" font-family="{MONO_FONT}" font-size="10" font-weight="600" letter-spacing="0.06em" fill="{t["ink_muted"]}">COMMIT VELOCITY // {len(series)}-WEEK CADENCE</text>
  <text x="1152" y="146" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{t["ink_secondary"]}">PEAK: {max(series)}/W · AVG: {avg_val:.1f}/W · ACTIVE WEEKS: {int(telemetry.get("active_weeks") or 0)}/{len(series)}</text>
  {"".join(grid_lines)}
  <path d="{area_d}" fill="url(#spark-grad-{theme_name})"/>
  <path class="spark-sweep" d="{line_d}" fill="none" stroke="{t["teal"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{peak_x}" cy="{peak_y}" r="4.5" fill="{t["amber"]}" stroke="{t["bg"]}" stroke-width="1.5"/>
  <rect x="{badge_x:.1f}" y="{badge_y:.1f}" width="76" height="18" rx="4" fill="{t["amber_soft"]}" stroke="{t["amber"]}" stroke-width="0.9"/>
  <text x="{badge_x + 38:.1f}" y="{badge_y + 12:.1f}" text-anchor="middle" font-family="{MONO_FONT}" font-size="8.5" font-weight="700" fill="{t["amber"]}">PEAK {max(series)}</text>
  <circle r="4.2" fill="{t["cobalt"]}">
    <animateMotion path="{line_d}" dur="7.5s" repeatCount="indefinite"/>
  </circle>

  <!-- Row 2 Left: Animated Donut + Language Breakdown -->
  <rect x="28" y="302" width="620" height="248" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.1"/>
  <text x="46" y="326" font-family="{MONO_FONT}" font-size="10" font-weight="600" letter-spacing="0.06em" fill="{t["ink_muted"]}">LANGUAGE FINGERPRINT // DONUT &amp; REPO SHARE</text>
  <circle cx="{donut_cx}" cy="{donut_cy}" r="{donut_r}" fill="none" stroke="{t["elevated"]}" stroke-width="18"/>
  {"".join(donut_segments)}
  <text x="{donut_cx}" y="{donut_cy - 4}" text-anchor="middle" font-family="{SANS_FONT}" font-size="15" font-weight="700" fill="{t["ink_primary"]}">{esc(top_lang_name, 10)}</text>
  <text x="{donut_cx}" y="{donut_cy + 15}" text-anchor="middle" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" fill="{t["teal"]}">{esc(top_lang_pct)}</text>
  {"".join(lang_rows)}
  <text x="46" y="538" font-family="{MONO_FONT}" font-size="8.8" fill="{t["ink_muted"]}">BYTE-WEIGHTED AGGREGATION ACROSS NON-FORK PUBLIC REPOSITORIES</text>

  <!-- Row 2 Right: Activity Distribution -->
  <rect x="664" y="302" width="508" height="248" rx="10" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1.1"/>
  <text x="688" y="326" font-family="{MONO_FONT}" font-size="10" font-weight="600" letter-spacing="0.06em" fill="{t["ink_muted"]}">ACTIVITY DISTRIBUTION // CONTRIBUTION MIX</text>
  {"".join(act_rows)}
  <line x1="688" y1="518" x2="1150" y2="518" stroke="{t["hairline"]}" stroke-width="1"/>
  <text x="688" y="537" font-family="{MONO_FONT}" font-size="8.8" fill="{t["ink_muted"]}">TELEMETRY SYNCED VIA GITHUB GRAPHQL + REST PIPELINE</text>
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
