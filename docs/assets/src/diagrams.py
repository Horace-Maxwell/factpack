"""Generate the architecture diagrams (diagram-design HTML + inline SVG, light and dark).

Drawn with the diagram-design skill (https://github.com/cathrynlavery/diagram-design): its node, connector, label and
legend primitives, in FactPack's README colors. Usage: python3 docs/assets/src/diagrams.py, then render.sh exports
the PNGs. Geometry sits on a 4px grid; check with the skill's scripts/self_check.py and scripts/verify_geometry.py.
"""
from __future__ import annotations

import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

SKINS = {
    "light": dict(paper="#ffffff", paper2="#f6f5f2", ink=(11, 11, 11), muted=(82, 81, 78), soft=(107, 106, 101),
                  accent=(31, 111, 209), backend="#ffffff", tint=0.08, page="#ffffff"),
    "dark": dict(paper="#0d1117", paper2="#161b22", ink=(240, 239, 236), muted=(195, 194, 183), soft=(139, 148, 158),
                 accent=(57, 135, 229), backend="#161b22", tint=0.12, page="#0d1117"),
}
SANS = "'Geist', system-ui, sans-serif"
MONO = "'Geist Mono', ui-monospace, monospace"
SERIF = "'Instrument Serif', serif"
FONTS = ("https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600"
         "&family=Geist+Mono:wght@400;500;600&display=swap")


def hx(rgb: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % rgb


def rgba(rgb: tuple[int, int, int], a: float) -> str:
    return f"rgba({rgb[0]},{rgb[1]},{rgb[2]},{a:g})"


def mask_w(text: str, size: float = 8, track: float = 0.06) -> int:
    """Arrow-label plate width: the style guide's 0.62em mono budget plus tracking and 8px padding, up to a multiple of 4."""
    w = len(text) * size * (0.62 + track) + 8
    return int(math.ceil(w / 4) * 4)


class Svg:
    def __init__(self, skin: str, slug: str, w: int, h: int, title: str, desc: str):
        self.k, self.slug, self.w, self.h = SKINS[skin], slug, w, h
        self.title, self.desc = title, desc
        self.zones: list[str] = []
        self.arrows: list[str] = []
        self.labels: list[str] = []
        self.nodes: list[str] = []
        self.extra: list[str] = []

    # colors by role
    @property
    def ink(self) -> str: return hx(self.k["ink"])
    @property
    def muted(self) -> str: return hx(self.k["muted"])
    @property
    def soft(self) -> str: return hx(self.k["soft"])
    @property
    def accent(self) -> str: return hx(self.k["accent"])

    def treatment(self, kind: str) -> tuple[str, str, str]:
        """fill, stroke, extra stroke attributes for a node type (style-guide 'Node type -> treatment')."""
        k = self.k
        return {
            "focal": (rgba(k["accent"], k["tint"]), self.accent, ""),
            "backend": (k["backend"], self.ink, ""),
            "store": (rgba(k["ink"], 0.05), self.muted, ""),
            "external": (rgba(k["ink"], 0.03), rgba(k["ink"], 0.30), ""),
            "input": (rgba(k["muted"], 0.10), self.soft, ""),
            "model": (k["paper"], self.soft, ' stroke-dasharray="4,3"'),
            "recovery": (k["paper"], self.muted, ' stroke-dasharray="5,4"'),
            "terminal": (rgba(k["ink"], 0.04), self.muted, ' stroke-dasharray="3,3"'),
        }[kind]

    def zone(self, x: int, y: int, w: int, h: int, label: str, *, label_x: int | None = None) -> None:
        k = self.k
        lw = mask_w(label, 7, 0.14)
        lx = label_x if label_x is not None else x + 16
        self.zones.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{rgba(k["ink"], 0.02)}" '
            f'stroke="{rgba(k["ink"], 0.10)}" stroke-width="0.8"/>\n'
            f'<rect x="{lx}" y="{y + 4}" width="{lw}" height="12" rx="2" fill="{k["paper"]}"/>\n'
            f'<text x="{lx + lw / 2:g}" y="{y + 13}" fill="{self.soft}" font-size="7" font-family="{MONO}" '
            f'text-anchor="middle" letter-spacing="0.14em">{label}</text>')

    def band(self, x: int, y: int, w: int, h: int, label: str) -> None:
        k = self.k
        self.zones.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{rgba(k["ink"], 0.025)}" '
            f'stroke="{rgba(k["ink"], 0.10)}" stroke-width="0.8"/>\n'
            f'<text x="{x + 16}" y="{y + 16}" fill="{self.soft}" font-size="8" font-family="{MONO}" '
            f'letter-spacing="0.14em">{label}</text>')

    def lane(self, y: int, label: str, x1: int = 40, x2: int = 920, strong: bool = False) -> None:
        k = self.k
        self.zones.append(
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{rgba(k["ink"], 0.22 if strong else 0.10)}" stroke-width="1"/>')
        if label:
            self.zones.append(
                f'<text x="{x1 + 4}" y="{y + 20}" fill="{self.soft}" font-size="8" font-family="{MONO}" '
                f'letter-spacing="0.18em">{label}</text>')

    def arrow(self, d: str, *, accent: bool = False, dashed: bool = False) -> None:
        color = self.accent if accent else self.muted
        marker = "arrow-accent" if accent else "arrow"
        width = "1.4" if accent else ("1" if dashed else "1.2")
        dash = ' stroke-dasharray="4,3"' if dashed else ""
        tag = "line" if d.startswith("L:") else "path"
        if tag == "line":
            x1, y1, x2, y2 = d[2:].split(",")
            geo = f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"'
        else:
            geo = f'd="{d}" fill="none"'
        self.arrows.append(f'<{tag} {geo} stroke="{color}" stroke-width="{width}"{dash} '
                           f'marker-end="url(#{marker})"/>')

    def label(self, cx: float, y: int, text: str, *, accent: bool = False, anchor: str = "middle") -> None:
        """Masked arrow label. y is the top of the 12px plate; cx its center (or its left edge with anchor=start)."""
        w = mask_w(text)
        x = cx - w / 2 if anchor == "middle" else cx
        tx = x + w / 2
        color = self.accent if accent else self.muted
        self.labels.append(
            f'<rect x="{x:g}" y="{y}" width="{w}" height="12" rx="2" fill="{self.k["paper"]}"/>\n'
            f'<text x="{tx:g}" y="{y + 9}" fill="{color}" font-size="8" font-family="{MONO}" '
            f'text-anchor="middle" letter-spacing="0.06em">{text}</text>')

    def node(self, x: int, y: int, w: int, h: int, name: str, sub: str = "", *, kind: str = "backend",
             tag: str = "", rx: int = 6, ring: bool = False) -> None:
        fill, stroke, extra = self.treatment(kind)
        cx = x + w / 2
        parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{self.k["paper"]}"/>',
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="1"{extra}/>']
        if tag:
            tw = max(28, int(math.ceil((len(tag) * 7 * 0.70 + 8) / 4) * 4))
            tag_stroke = rgba(self.k["accent"], 0.5) if kind == "focal" else (
                rgba(self.k["ink"], 0.40) if kind == "backend" else rgba(self.k["muted"], 0.45))
            tag_fill = self.accent if kind == "focal" else self.soft
            parts.append(f'<rect x="{x + 8}" y="{y + 8}" width="{tw}" height="12" rx="2" fill="none" '
                         f'stroke="{tag_stroke}" stroke-width="0.8"/>')
            parts.append(f'<text x="{x + 8 + tw / 2:g}" y="{y + 17}" fill="{tag_fill}" font-size="7" '
                         f'font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{tag}</text>')
        if ring:  # end-state marker (ringed dot), clear of the name
            parts.append(f'<circle cx="{x + 14}" cy="{y + 14}" r="6" fill="none" stroke="{self.accent}"/>')
            parts.append(f'<circle cx="{x + 14}" cy="{y + 14}" r="3.5" fill="{self.accent}"/>')
        name_y = y + h / 2 + (4 if tag else -2) + (0 if sub else 6)
        parts.append(f'<text x="{cx:g}" y="{name_y:g}" fill="{self.ink}" font-size="12" font-weight="600" '
                     f'font-family="{SANS}" text-anchor="middle">{name}</text>')
        if sub:
            parts.append(f'<text x="{cx:g}" y="{name_y + 16:g}" fill="{self.muted}" font-size="9" '
                         f'font-family="{MONO}" text-anchor="middle">{sub}</text>')
        self.nodes.append("\n".join(parts))

    def callout(self, x: int, y: int, lines: list[str], leader: str, dot: tuple[int, int], anchor: str = "start") -> None:
        k = self.k
        out = [f'<path d="{leader}" fill="none" stroke="{rgba(k["ink"], 0.40)}" stroke-width="1" stroke-dasharray="4,3"/>',
               f'<circle cx="{dot[0]}" cy="{dot[1]}" r="2" fill="{self.ink}"/>']
        for i, line in enumerate(lines):
            out.append(f'<text x="{x}" y="{y + i * 18}" fill="{self.ink}" font-size="14" font-style="italic" '
                       f'font-family="{SERIF}" text-anchor="{anchor}">{line}</text>')
        self.extra.append("\n".join(out))

    def legend(self, y: int, items: list[tuple[str, str]]) -> None:
        """Bottom strip: hairline, LEGEND eyebrow, then swatches. Item kinds: a node treatment, or arrow / accent / dashed."""
        k = self.k
        out = [f'<line x1="40" y1="{y}" x2="{self.w - 40}" y2="{y}" stroke="{rgba(k["ink"], 0.10)}" stroke-width="0.8"/>',
               f'<text x="40" y="{y + 16}" fill="{self.muted}" font-size="8" font-family="{MONO}" '
               f'letter-spacing="0.18em">LEGEND</text>']
        x, sy = 40, y + 32
        for kind, text in items:
            if kind in ("arrow", "accent", "dashed"):
                color = self.accent if kind == "accent" else self.muted
                marker = "arrow-accent" if kind == "accent" else "arrow"
                dash = ' stroke-dasharray="4,3"' if kind == "dashed" else ""
                width = "1.4" if kind == "accent" else ("1" if kind == "dashed" else "1.2")
                out.append(f'<line x1="{x}" y1="{sy + 5}" x2="{x + 28}" y2="{sy + 5}" stroke="{color}" '
                           f'stroke-width="{width}"{dash} marker-end="url(#{marker})"/>')
                tx = x + 36
            else:
                fill, stroke, extra = self.treatment(kind)
                out.append(f'<rect x="{x}" y="{sy}" width="14" height="10" rx="2" fill="{fill}" stroke="{stroke}" '
                           f'stroke-width="1"{extra}/>')
                tx = x + 20
            out.append(f'<text x="{tx}" y="{sy + 8}" fill="{self.muted}" font-size="8.5" font-family="{SANS}">{text}</text>')
            x = tx + int(math.ceil((len(text) * 8.5 * 0.46 + 36) / 4) * 4)
        self.extra.append("\n".join(out))

    def render(self) -> str:
        k, s = self.k, self.slug
        marker = lambda mid, color: (f'<marker id="{mid}" markerWidth="8" markerHeight="6" refX="7" refY="3" '
                                     f'orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{color}"/></marker>')
        body = "\n\n".join(["\n".join(self.zones), "\n".join(self.arrows), "\n".join(self.labels),
                            "\n".join(self.nodes), "\n".join(self.extra)])
        return (f'<svg viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" '
                f'aria-labelledby="{s}-title {s}-desc">\n'
                f'<title id="{s}-title">{self.title}</title>\n<desc id="{s}-desc">{self.desc}</desc>\n'
                f'<defs>\n{marker("arrow", self.muted)}\n{marker("arrow-accent", self.accent)}\n</defs>\n'
                f'<rect width="100%" height="100%" fill="{k["paper"]}"/>\n\n{body}\n</svg>')


def page(svg: Svg, eyebrow: str, h1: str) -> str:
    k = svg.k
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{h1} · FactPack</title>
  <!-- Generated by diagrams.py: edit that file, not this one. -->
  <link href="{FONTS.replace('&', '&amp;')}" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: {SANS}; background: {k["page"]}; color: {svg.ink}; min-height: 100vh; display: flex;
           align-items: center; justify-content: center; padding: 3rem 2rem; }}
    .frame {{ max-width: 1040px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{ font-family: {MONO}; font-size: 0.66rem; font-weight: 500; letter-spacing: 0.18em;
               text-transform: uppercase; color: {svg.muted}; margin-bottom: 0.5rem; }}
    h1 {{ font-family: {SERIF}; font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem); font-weight: 400;
         letter-spacing: -0.02em; line-height: 1.15; color: {svg.ink}; margin-bottom: 1.5rem; }}
    svg {{ width: 100%; min-width: {svg.w}px; display: block; }}
    @media print {{
      .diagram-container {{ overflow-x: visible; }}
      svg {{ min-width: 0; }}
    }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <div class="diagram-container">
{svg.render()}
    </div>
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------- 1. architecture overview

def overview(skin: str) -> tuple[Svg, str, str]:
    slug = "arch-overview" + ("-dark" if skin == "dark" else "")
    d = Svg(skin, slug, 960, 512, "How FactPack fits together",
            "Architecture of FactPack: a daily run, called every five minutes, drives the edition pipeline, which "
            "fetches 600+ sources and asks an LLM API; every draft passes the guards before the brief is published, "
            "each day is saved for replay, and factpack check gives agents the same guards.")
    d.zone(40, 160, 688, 264, "SELF-HOSTED · YOUR MACHINE OR CI")

    # arrows first
    d.arrow("L:216,224,264,224")                                        # run -> pipeline
    d.arrow("L:312,104,312,192")                                        # sources -> pipeline
    d.arrow("M 456,192 V 68 Q 456,60 464,60 H 600")                     # pipeline -> LLM
    d.arrow("M 600,84 H 488 Q 480,84 480,92 V 192", dashed=True)        # LLM -> pipeline
    d.arrow("L:504,224,552,224")                                        # pipeline -> guards
    d.arrow("L:712,224,760,224", accent=True)                           # guards -> brief
    d.arrow("L:316,256,316,336")                                        # pipeline -> local data
    d.arrow("L:372,336,372,256", dashed=True)                           # local data -> pipeline (replay)
    d.arrow("L:760,368,712,368")                                        # agent -> check
    d.arrow("L:632,336,632,256")                                        # check -> guards

    d.label(240, 204, "BUILD")
    d.label(312 - 8 - mask_w("FETCH") / 2, 142, "FETCH")
    d.label(532, 40, "PROMPTS")
    d.label(544, 92, "JSON")
    d.label(528, 204, "DRAFTS")
    d.label(736, 204, "PUBLISH", accent=True)
    d.label(316 - 8 - mask_w("SAVE") / 2, 290, "SAVE")
    d.label(380, 290, "REPLAY", anchor="start")
    d.label(640, 290, "SAME CODE", anchor="start")
    d.label(736, 348, "RUNS")

    d.node(240, 40, 144, 64, "600+ sources", "RSS, HN, GitHub, arXiv", kind="external", tag="EXT")
    d.node(600, 40, 144, 64, "LLM API", "OpenAI-compatible", kind="external", tag="EXT")
    d.node(56, 192, 160, 64, "Daily run", "factpack run, every 5 min", tag="CLI")
    d.node(264, 192, 240, 64, "Edition pipeline", "fetch · select · write", tag="CORE")
    d.node(552, 192, 160, 64, "Guards", "numbers · names · quotes", kind="focal", tag="GATE")
    d.node(760, 192, 160, 64, "Brief &amp; archive", "chat · Markdown · RSS", kind="external", tag="EXT")
    d.node(264, 336, 160, 64, "Local data", "frozen pools · ledger", kind="store", tag="DISK")
    d.node(552, 336, 160, 64, "Check any text", "factpack check", tag="CLI")
    d.node(760, 336, 160, 64, "Your agent", "Claude Code · Codex", kind="input", tag="AGENT")

    d.legend(448, [("focal", "Guards: decide what is published"), ("backend", "FactPack"), ("store", "Local data"),
                   ("external", "Outside service"), ("input", "Your agent"), ("accent", "Publish"),
                   ("dashed", "Model reply · replay")])
    return d, "Architecture · FactPack", "How FactPack fits together"


# ---------------------------------------------------------------- 2. one edition: model lane vs code lane

def edition(skin: str) -> tuple[Svg, str, str]:
    slug = "arch-edition" + ("-dark" if skin == "dark" else "")
    d = Svg(skin, slug, 960, 440, "One edition: the model proposes, code disposes",
            "Swimlane of one FactPack edition: code collects and freezes the day's input, the model triages and picks "
            "the lineup, code enforces quotas, the model writes the cards, and code's guards cut any unsupported "
            "sentence before publishing.")
    d.lane(40, "MODEL · PROPOSES", strong=True)
    d.lane(168, "CODE · DECIDES")
    d.lane(296, "", strong=True)

    col = lambda i: 44 + i * 152                # column left edges, nodes are 112 wide
    my, cy = 80, 208                            # node tops in the model and code lanes

    d.arrow("M 156,240 H 244 Q 252,240 252,232 V 144")                  # collect -> triage
    d.arrow("L:308,112,348,112")                                        # triage -> editor
    d.arrow("L:404,144,404,208")                                        # editor -> quotas
    d.arrow("M 460,240 H 548 Q 556,240 556,232 V 144")                  # quotas -> cards
    d.arrow("M 612,112 H 700 Q 708,112 708,120 V 208", accent=True)     # cards -> guards
    d.arrow("L:764,240,804,240")                                        # guards -> publish

    d.label(260, 186, "CLUSTERS", anchor="start")
    d.label(412, 170, "LINEUP", anchor="start")
    d.label(564, 186, "STORIES", anchor="start")
    d.label(716, 176, "DRAFTS", anchor="start", accent=True)

    d.node(col(0), cy, 112, 64, "Collect", "frozen daily pool")
    d.node(col(1), my, 112, 64, "Triage", "scores stories", kind="model")
    d.node(col(2), my, 112, 64, "Editor", "picks the lineup", kind="model")
    d.node(col(2), cy, 112, 64, "Quotas", "limits · dedup")
    d.node(col(3), my, 112, 64, "Card writers", "full text → cards", kind="model")
    d.node(col(4), cy, 112, 64, "Guards", "cuts unsupported", kind="focal")
    d.node(col(5), cy, 112, 64, "Publish", "polish → chat")

    d.callout(44, 332, ["each day's input is frozen, so a change can be replayed on it"],
              "M 140,318 Q 112,300 100,276", (100, 274))
    d.callout(916, 332, ["a number, name or quote the sources lack is cut"],
              "M 760,318 Q 724,300 708,276", (708, 274), anchor="end")

    d.legend(368, [("model", "Model step: proposes"), ("backend", "Code step: decides"),
                   ("focal", "Guards"), ("arrow", "Hand-off"), ("accent", "Every draft goes to the guards")])
    return d, "Swimlane · one edition", "The model proposes, code disposes"


# ---------------------------------------------------------------- 3. the daily run's lifecycle

def daily_run(skin: str) -> tuple[Svg, str, str]:
    slug = "arch-daily-run" + ("-dark" if skin == "dark" else "")
    d = Svg(skin, slug, 960, 544, "How the daily run recovers",
            "Lifecycle of factpack run, called every five minutes: Wait, Build, Hold and Send lead to Delivered; a failed "
            "build or send backs off and retries where it stopped; past the give-up time the day ends as Gave up, with "
            "an alert.")
    d.band(40, 40, 880, 120, "EACH DAY · ONE STEP PER 5-MINUTE CALL")
    d.band(40, 200, 880, 120, "WAIT AND RETRY")
    d.band(40, 344, 880, 120, "IF NOTHING WORKS")

    px = [56, 240, 424, 608, 792]               # phase left edges, 112 wide
    y, cy = 76, 108

    d.arrow(f"L:168,{cy},240,{cy}")
    d.arrow(f"L:352,{cy},424,{cy}")
    d.arrow(f"L:536,{cy},608,{cy}")
    d.arrow(f"L:720,{cy},792,{cy}", accent=True)
    d.arrow("M 316,140 V 248 Q 316,256 324,256 H 400")                  # build fails
    d.arrow("M 400,280 H 284 Q 276,280 276,272 V 140", dashed=True)     # retry build
    d.arrow("M 644,140 V 248 Q 644,256 636,256 H 560")                  # send fails
    d.arrow("M 560,280 H 676 Q 684,280 684,272 V 140", dashed=True)     # retry send
    d.arrow("L:480,300,480,380")                                        # give up

    d.label(204, 88, "PREPARE_AT")
    d.label(388, 88, "BUILT")
    d.label(572, 88, "SEND_AT")
    d.label(756, 88, "ALL SENT", accent=True)
    d.label(324, 188, "FAILED", anchor="start")
    d.label(276 - 8 - mask_w("RETRY"), 188, "RETRY", anchor="start")
    d.label(644 - 8 - mask_w("FAILED"), 188, "FAILED", anchor="start")
    d.label(692, 188, "RETRY", anchor="start")
    d.label(488, 334, "GIVE_UP_AT", anchor="start")

    d.node(px[0], y, 112, 64, "Wait", "before prepare_at", rx=8)
    d.node(px[1], y, 112, 64, "Build", "fetch → digest", rx=8)
    d.node(px[2], y, 112, 64, "Hold", "until send_at", rx=8)
    d.node(px[3], y, 112, 64, "Send", "never twice", rx=8)
    d.node(px[4], y, 112, 64, "Delivered", "marked on disk", kind="focal", rx=8, ring=True)
    d.node(400, 236, 160, 64, "Back off", "0–60 min, by cause", kind="recovery", tag="RECOVERY", rx=8)
    d.node(400, 380, 160, 64, "Gave up", "alert · heartbeat fail", kind="terminal", tag="TERMINAL", rx=8)

    d.callout(904, 408, ["a reboot or an outage is only a missed call:", "the next one picks up from the files on disk"],
              "M 790,390 Q 780,250 724,146", (722, 144), anchor="end")

    d.legend(484, [("backend", "Phase"), ("focal", "Delivered"), ("recovery", "Retry state"),
                   ("terminal", "Terminal"), ("arrow", "Transition"), ("dashed", "Retry"),
                   ("accent", "Success")])
    return d, "Lifecycle · factpack run", "How the daily run recovers"


def main() -> None:
    for build in (overview, edition, daily_run):
        for skin in ("light", "dark"):
            svg, eyebrow, h1 = build(skin)
            (HERE / f"{svg.slug}.html").write_text(page(svg, eyebrow, h1))
            print("wrote", svg.slug + ".html")


if __name__ == "__main__":
    main()
