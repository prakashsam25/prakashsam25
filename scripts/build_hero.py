"""Render the README header in a dark and a light variant."""

from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "hero.svg": {
        "bg1": "#0a0b14", "bg2": "#11122a", "grid": "#ffffff", "grid_opacity": "0.035",
        "name": "#f5f3ff", "role": "#c4b5fd", "muted": "#8b8fb3", "ring": "#a78bfa",
        "glow1": "#7c3aed", "glow2": "#db2777", "dot": "#f472b6",
    },
    "hero-light.svg": {
        "bg1": "#fbfaff", "bg2": "#f3efff", "grid": "#1e1b4b", "grid_opacity": "0.05",
        "name": "#1e1b4b", "role": "#6d28d9", "muted": "#6b6f8e", "ring": "#7c3aed",
        "glow1": "#c4b5fd", "glow2": "#fbcfe8", "dot": "#db2777",
    },
}

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="Prakash Samanta, Technical Lead · Software Engineer">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{bg1}"/>
      <stop offset="1" stop-color="{bg2}"/>
    </linearGradient>
    <radialGradient id="g1" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{glow1}" stop-opacity="0.55"/>
      <stop offset="1" stop-color="{glow1}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g2" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{glow2}" stop-opacity="0.4"/>
      <stop offset="1" stop-color="{glow2}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{grid}" stroke-opacity="{grid_opacity}"/>
    </pattern>
    <clipPath id="card"><rect width="1200" height="300" rx="20"/></clipPath>
    <style>
      .font {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .spin {{ transform-origin: 960px 150px; animation: spin 60s linear infinite; }}
      .spin.slow {{ animation-duration: 90s; animation-direction: reverse; }}
      .spin.fast {{ animation-duration: 36s; }}
      .drift {{ animation: drift 14s ease-in-out infinite alternate; }}
      @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
      @keyframes drift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-40px, 18px); }} }}
      @media (prefers-reduced-motion: reduce) {{ .spin, .drift {{ animation: none; }} }}
    </style>
  </defs>
  <g clip-path="url(#card)">
    <rect width="1200" height="300" fill="url(#bg)"/>
    <rect width="1200" height="300" fill="url(#grid)"/>
    <g class="drift">
      <circle cx="930" cy="110" r="230" fill="url(#g1)"/>
      <circle cx="1080" cy="240" r="170" fill="url(#g2)"/>
    </g>
    <g fill="none" stroke="{ring}">
      <circle cx="960" cy="150" r="54" stroke-opacity="0.55"/>
      <g class="spin fast">
        <circle cx="960" cy="150" r="92" stroke-opacity="0.4" stroke-dasharray="2 10"/>
        <circle cx="1052" cy="150" r="4.5" fill="{dot}" stroke="none"/>
      </g>
      <g class="spin slow">
        <circle cx="960" cy="150" r="132" stroke-opacity="0.28" stroke-dasharray="80 14 4 14"/>
        <circle cx="960" cy="18" r="3.5" fill="{ring}" stroke="none"/>
      </g>
      <g class="spin">
        <circle cx="960" cy="150" r="176" stroke-opacity="0.16"/>
        <circle cx="836" cy="275" r="3" fill="{dot}" stroke="none" fill-opacity="0.8"/>
      </g>
    </g>
    <circle cx="960" cy="150" r="6" fill="{dot}"/>
    <g class="font">
      <text class="mono" x="72" y="104" font-size="15" letter-spacing="3" fill="{muted}">HI, I'M</text>
      <text x="70" y="166" font-size="60" font-weight="700" letter-spacing="-1.5" fill="{name}">Prakash Samanta</text>
      <text x="72" y="208" font-size="22" font-weight="500" fill="{role}">Technical Lead · Software Engineer</text>
      <text class="mono" x="72" y="244" font-size="14" fill="{muted}">backend systems · AI products · team leadership</text>
    </g>
  </g>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (ASSETS / name).write_text(TEMPLATE.format(**theme))


if __name__ == "__main__":
    main()
