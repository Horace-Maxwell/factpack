"""Write shot-chat.html and shot-edition*.html from a real `factpack demo` run (fictional news), for the README
screenshots. render.sh turns them into PNGs."""
import contextlib
import html
import io
import re
import tempfile
from pathlib import Path

import markdown

from factpack.demo import run

HERE = Path(__file__).parent
MARK = (HERE / "mark.svg").read_text().split("\n", 1)[1].rsplit("</svg>", 1)[0]


def mark(size: int) -> str:
    return f'<svg viewBox="0 0 512 512" width="{size}" height="{size}">{MARK}</svg>'


def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r'<code>\1</code>', s)
    s = re.sub(r"\[([^\]]+)\]\(&lt;([^)]+)&gt;\)", r'<a>\1</a>', s)
    return s


def chat_html(text: str) -> str:
    out, in_list = [], None
    for line in text.split("\n"):
        tag = "ol" if re.match(r"\d+\. ", line) else "ul" if line.startswith("- ") else None
        if in_list and tag != in_list:
            out.append(f"</{in_list}>")
            in_list = None
        if tag and not in_list:
            out.append(f"<{tag}>")
            in_list = tag
        if tag:
            out.append(f"<li>{inline(re.sub(r'^(\d+\. |- )', '', line))}</li>")
        elif line.startswith("## "):
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("### "):
            out.append(f"<h3>{inline(line[4:])}</h3>")
        elif line.startswith("> "):
            out.append(f"<blockquote>{inline(line[2:])}</blockquote>")
        elif line.startswith("-# "):
            out.append(f"<p class=sub>{inline(line[3:])}</p>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    if in_list:
        out.append(f"</{in_list}>")
    return "\n".join(out)


def demo_output(lang: str) -> tuple[str, str, str]:
    """(day, first chat message, full Markdown edition) from a real demo run."""
    with tempfile.TemporaryDirectory() as tmp:
        with contextlib.redirect_stdout(io.StringIO()):
            assert run(Path(tmp), color=False, lang=lang) == 0
        day = next(Path(tmp).iterdir())
        chat = (day / "discord.txt").read_text().split("\n\n=====\n\n")[0]
        md = next(day.glob("*.md")).read_text()
        return day.name, chat, md


FONT = '-apple-system, "SF Pro Text", "Segoe UI", "PingFang SC", "Noto Sans SC", sans-serif'
def chat_page(name: str, chat: str, when: str) -> None:
    (HERE / name).write_text(f"""<!doctype html><meta charset="utf-8"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ width: 820px; height: 1000px; background: transparent; font: 15px/1.5 {FONT}; padding: 10px; }}
.win {{ height: 980px; display: grid; grid-template-columns: 62px 190px 1fr; border-radius: 14px; overflow: hidden;
        background: #313338; color: #dbdee1; box-shadow: 0 20px 50px -20px rgba(0,0,0,.6); border: 1px solid #1e1f22; }}
.rail {{ background: #1e1f22; display: flex; flex-direction: column; align-items: center; gap: 10px; padding-top: 12px; }}
.rail .s {{ width: 42px; height: 42px; border-radius: 14px; background: #2b2d31; display: grid; place-items: center; }}
.rail .s.on {{ background: transparent; }}
.side {{ background: #2b2d31; padding: 14px 10px; font-size: 14px; }}
.side h4 {{ color: #f2f3f5; font-size: 15px; padding: 0 6px 14px; border-bottom: 1px solid #1f2023; margin-bottom: 12px; }}
.side .grp {{ font-size: 11.5px; font-weight: 700; letter-spacing: .04em; color: #949ba4; text-transform: uppercase; margin: 6px 6px 6px; }}
.side .ch {{ color: #949ba4; padding: 5px 8px; border-radius: 6px; margin: 1px 0; }}
.side .ch.on {{ background: #404249; color: #f2f3f5; }}
.main {{ display: flex; flex-direction: column; min-width: 0; }}
.top {{ height: 48px; border-bottom: 1px solid #26272b; display: flex; align-items: center; padding: 0 16px; font-weight: 700; color: #f2f3f5; gap: 8px; }}
.top span {{ color: #80848e; font-weight: 400; font-size: 13px; }}
.msg {{ display: grid; grid-template-columns: 44px 1fr; gap: 12px; padding: 16px 18px; }}
.who b {{ color: #f2f3f5; }} .who .bot {{ font-size: 10px; font-weight: 700; background: #2a78d6; color: #fff; border-radius: 4px; padding: 1px 5px; margin: 0 6px; vertical-align: 2px; }}
.who small {{ color: #949ba4; font-size: 12px; }}
.body h2 {{ font-size: 19px; color: #f2f3f5; margin: 8px 0 4px; }} .body h3 {{ font-size: 15.5px; color: #f2f3f5; margin: 10px 0 2px; }}
.body blockquote {{ border-left: 4px solid #4e5058; padding-left: 10px; margin: 4px 0; color: #dbdee1; }}
.body ol, .body ul {{ padding-left: 22px; margin: 2px 0; }} .body li {{ margin: 3px 0; }}
.body code {{ font: 12.5px "SF Mono", Menlo, monospace; background: #2b2d31; border: 1px solid #232428; border-radius: 4px; padding: 1px 4px; }}
.body a {{ color: #00a8fc; }} .body .sub {{ font-size: 12.5px; color: #949ba4; margin: 6px 0; }} .body p {{ margin: 3px 0; }}
</style><div class="win">
<div class="rail"><div class="s on">{mark(30)}</div><div class="s"></div><div class="s"></div></div>
<div class="side"><h4>Newsroom</h4><div class="grp">Text channels</div><div class="ch"># general</div><div class="ch on"># morning-brief</div><div class="ch"># alerts</div></div>
<div class="main"><div class="top"># morning-brief <span>· delivered by factpack daily --send</span></div>
<div class="msg"><div>{mark(44)}</div><div><div class="who"><b>FactPack</b><span class="bot">BOT</span><small>{when}</small></div>
<div class="body">{chat_html(chat)}</div></div></div></div></div>""")

STYLE = f"""<style>
* {{ box-sizing: border-box; }} body {{ margin: 0; width: 820px; height: 1000px; padding: 10px; background: transparent; font: 15px/1.6 {FONT}; }}
.win {{ height: 980px; border-radius: 14px; overflow: hidden; background: #fff; color: #1f2328; border: 1px solid #d1d9e0; box-shadow: 0 20px 50px -24px rgba(0,0,0,.35); }}
.bar {{ height: 40px; background: #f6f8fa; border-bottom: 1px solid #d1d9e0; display: flex; align-items: center; gap: 8px; padding: 0 14px; font: 13px "SF Mono", Menlo, monospace; color: #59636e; }}
.bar i {{ width: 11px; height: 11px; border-radius: 50%; display: inline-block; }}
.doc {{ padding: 6px 30px; }} h1 {{ font-size: 26px; margin: 14px 0 2px; }} h2 {{ font-size: 19px; border-bottom: 1px solid #d1d9e0; padding-bottom: 4px; margin: 18px 0 8px; }}
h3 {{ font-size: 16px; margin: 14px 0 4px; }} h4 {{ font-size: 15.5px; margin: 12px 0 4px; }} h5 {{ font-size: 15.5px; margin: 12px 0 4px; }}
blockquote {{ margin: 8px 0; padding: 0 12px; border-left: 4px solid #d1d9e0; color: #59636e; }} a {{ color: #0969da; text-decoration: none; }}
ol, ul {{ padding-left: 22px; margin: 6px 0; }} li {{ margin: 3px 0; }} p {{ margin: 6px 0; }} sub {{ color: #59636e; font-size: 12.5px; }}
</style>"""


def edition(name: str, text: str, title: str, height: int = 1000) -> None:
    body = markdown.markdown(text, extensions=["tables"])
    style = STYLE.replace("height: 1000px", f"height: {height}px").replace("height: 980px", f"height: {height - 20}px")
    (HERE / name).write_text(f"""<!doctype html><meta charset="utf-8">{style}<div class="win"><div class="bar">
<i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i>&nbsp;{html.escape(title)}</div>
<div class="doc">{body}</div></div>""")


for lang, suffix, when in (("en", "", "Today at 9:00 AM"), ("zh", "-zh", "今天 09:00")):
    day, chat, md = demo_output(lang)
    chat_page(f"shot-chat{suffix}.html", chat, when)
    edition(f"shot-edition{suffix}.html", md, next(n for n in [f"{day}-brief.md" if lang == "en" else f"{day}-早报.md"]))
    i = md.index("## 💹")
    edition(f"shot-edition-finance{suffix}.html", md[i:], f"{day}-{'brief' if lang == 'en' else '早报'}.md · {'Markets' if lang == 'en' else '金融'}", height=860)
print("ok")
