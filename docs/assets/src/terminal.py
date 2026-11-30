"""Write docs/assets/demo.svg: an animated terminal replaying the real output of `factpack demo`.

The text is captured from an actual run, not typed by hand; only the temporary output path is shortened."""
import contextlib
import html
import io
import re
import tempfile
from pathlib import Path

from factpack.demo import run

with tempfile.TemporaryDirectory() as tmp:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = run(Path(tmp), color=False)
    out = buf.getvalue().replace(str(Path(tmp)), "data/demo")
assert rc == 0, out
out = re.sub(r"· \d+\.\d+s", "· 0.2s", out)  # keep the image stable across runs

LH, X0, TOP, W = 21, 22, 64, 940
lines = out.rstrip("\n").split("\n")
H = TOP + LH * (len(lines) + 2) + 10


def style(line: str) -> str:
    if line.startswith("FactPack demo"):
        return "b"
    if line.startswith("      ") or line.startswith("  the model is scripted"):
        return "d"
    if re.match(r"\s+\d+/\d+ guards held", line):
        return "g"
    if line.startswith(("  brief:", "  chat:")):
        return "d"
    return ""


rows = []
t = 1.4  # seconds: after the command is "typed"
for i, line in enumerate(lines):
    y = TOP + LH * (i + 1)
    if not line.strip():
        t += 0.12
        continue
    esc = html.escape(line)
    esc = esc.replace("✓", '<tspan class="k">✓</tspan>').replace("✗ MISSED", '<tspan class="x">✗ MISSED</tspan>')
    for word in ("merged", "dropped", "replaced", "stripped", "kept"):
        esc = re.sub(rf"(</tspan> )({word})(\s)", rf'\1<tspan class="b">\2</tspan>\3', esc)
    rows.append(f'<text x="{X0}" y="{y}" class="{style(line)}" style="animation-delay:{t:.2f}s">{esc}</text>')
    t += 0.28 if line.startswith("  ✓") else 0.16
cursor_y = TOP + LH * (len(lines) + 1)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Terminal running factpack demo: 6 of 6 guards held">
<style>
  /* The resting state is the full output; the animation only delays each line (backwards fill), so a viewer
     that doesn't animate, or asks for reduced motion, still sees everything. */
  text {{ font: 14px "SF Mono", Menlo, "JetBrains Mono", Consolas, "PingFang SC", "Noto Sans Mono CJK SC", monospace; fill: #e6edf3; white-space: pre; animation: in .01s linear backwards; }}
  .d {{ fill: #8b949e; }} .b {{ font-weight: 700; }} .k {{ fill: #3987e5; font-weight: 700; }} .x {{ fill: #e66767; font-weight: 700; }}
  .g {{ fill: #3987e5; font-weight: 700; }} .p {{ fill: #8b949e; }}
  #cmd {{ animation: none; }} #typed {{ animation: type 1s steps(13) .2s backwards; }}
  #cursor {{ fill: #e6edf3; animation: in .01s linear backwards, blink 1s steps(1) infinite; }}
  @keyframes in {{ from {{ opacity: 0; }} to {{ opacity: 0; }} }}
  @keyframes type {{ from {{ clip-path: inset(0 100% 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ text, #typed, #cursor {{ animation: none !important; }} }}
</style>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="#0d1117" stroke="#30363d"/>
<circle cx="22" cy="20" r="6" fill="#ff5f57"/><circle cx="42" cy="20" r="6" fill="#febc2e"/><circle cx="62" cy="20" r="6" fill="#28c840"/>
<text x="{W/2}" y="25" text-anchor="middle" class="d" style="animation:none;font-size:12px">factpack demo · fictional news, real pipeline</text>
<text id="cmd" x="{X0}" y="{TOP}"><tspan class="p">$ </tspan><tspan id="typed">factpack demo</tspan></text>
{chr(10).join(rows)}
<rect id="cursor" x="{X0}" y="{cursor_y - 13}" width="8" height="16" style="animation-delay:{t:.2f}s,{t:.2f}s"/>
</svg>
'''
print(svg)
