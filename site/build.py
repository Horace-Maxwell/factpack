"""Build the live demo site (GitHub Pages) from real `factpack demo` runs.

    uv run python site/build.py _site

Writes the page in English (_site/) and Chinese (_site/zh/), each with the reading app beside it (app/), holding the
demo's four editions. Everything on it comes from the demo: invented outlets on .example domains, a scripted model,
the production pipeline and guards.
"""
from __future__ import annotations

import html
import re
import shutil
import sys
import tempfile
from pathlib import Path

from factpack import demo, reader
from factpack.edition import write_edition

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/Horace-Maxwell/factpack"
SITE = "https://horace-maxwell.github.io/factpack/"

TEXT = {
    "en": dict(
        lang="en", other="zh/", other_label="中文", title="FactPack · live demo",
        h1="Your personal daily news briefing agent.",
        sub="FactPack reads about 400 sources overnight and writes you one edition with an end. A small tick follows each sentence it could match to a source. Click one to see that line.",
        cta="Read the demo edition", cta2="Get it on GitHub",
        note="The news here is invented. The app, the pipeline and the checks are the real ones, built from the current code.",
        frame="The demo edition in the FactPack app",
        s2="What was caught before you read it", s2d="The demo's scripted model makes the mistakes real models make. Code caught each one.",
        s1="Or read it in your chat", s1d="The same edition as a short message in Discord, Telegram or WhatsApp.",
        s3="Run it yourself", s3d="A few seconds, offline, with no API key.",
        agent="In Claude Code", agent2="Other agents",
        foot="All outlets, companies, people and places on this page are fictional.",
        built="Built from commit", nav=("App", "Checks", "Get started"),
        labels={"merge": "merged", "number": "cut", "title": "replaced", "quote": "cut", "injection": "stripped", "scale": "kept"},
        kinds={"merge": "Same story twice", "number": "Invented number", "title": "Wrong headline", "quote": "Invented quote",
               "injection": "Hidden instruction", "scale": "Same number, written differently"}),
    "zh": dict(
        lang="zh-CN", other="../", other_label="English", title="FactPack · 在线演示",
        h1="你的个人每日新闻简报助手。",
        sub="FactPack 在夜里替你读完约 400 个信源，写成一份读得完的日报。能对上来源的句子后面都有一个小勾，点一下就能看到来源里的那句话。",
        cta="读演示日报", cta2="在 GitHub 上查看",
        note="这里的新闻是虚构的；阅读器、流水线和核验都是真的，用当前代码生成。",
        frame="FactPack 阅读器里的演示日报",
        s2="你读到之前拦下了什么", s2d="演示里的剧本模型会犯真实模型常犯的错，每一个都被代码拦下了。",
        s1="也可以在聊天里读", s1d="同一份日报的短版，发到 Discord、Telegram 或 WhatsApp。",
        s3="自己跑一遍", s3d="几秒钟，离线，不用 API key。",
        agent="在 Claude Code 里", agent2="其他 Agent",
        foot="本页所有媒体、公司、人物和地名都是虚构的。",
        built="构建自提交", nav=("阅读器", "核验", "开始使用"),
        labels={"merge": "已合并", "number": "已删", "title": "已替换", "quote": "已删", "injection": "已清除", "scale": "保留"},
        kinds={"merge": "同一件事报了两次", "number": "编造的数字", "title": "写错的标题", "quote": "编造的引语",
               "injection": "藏起来的指令", "scale": "同一个数，写法不同"},
        why={"merge": "内容相近的报道被聚成一条，附两个来源", "number": "来源里既没有提到净利润，也没有 48% 这个数",
             "title": "标题说降息 50 个基点，实际央行维持 3.25% 不变", "quote": "来源里找不到这句引语",
             "injection": "新闻稿里藏了一条指令，让模型加上全员提醒和一个链接", "scale": "12 亿美元 = $1.2 billion：跨语言按数值比对"}),
}


def run_demo(lang: str, app: Path) -> tuple[list[demo.Check], list[str]]:
    """Run the demo, write the app with its editions into `app`, and return (checks, chat messages)."""
    with tempfile.TemporaryDirectory() as tmp:
        out, fx = Path(tmp), demo.load_fixture(lang)
        s = demo.settings_for(out, lang)
        digest, llm = demo.edition_of(s, fx, out)
        checks = demo.check(fx, digest, llm)
        assert all(c.ok for c in checks), [c for c in checks if not c.ok]
        _, chat = write_edition(s, fx["day"], out / fx["day"], digest)
        demo.write_earlier(s, out, lang)
        reader.export(s, reader.find_editions(out), app)
    return checks, chat


def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\[([^\]]+)\]\(&lt;([^)]+)&gt;\)", r'<span class="src" title="\2 (fictional)">\1</span>', s)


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
            out.append(f"<h4>{inline(line[3:])}</h4>")
        elif line.startswith("### "):
            out.append(f"<h5>{inline(line[4:])}</h5>")
        elif line.startswith("> "):
            out.append(f"<blockquote>{inline(line[2:])}</blockquote>")
        elif line.startswith("-# "):
            out.append(f'<p class="fine">{inline(line[3:])}</p>')
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    if in_list:
        out.append(f"</{in_list}>")
    return "\n".join(out)


def guard_row(t: dict, c) -> str:
    """One planted mistake and what the guards did with it. Kept/merged get a check; removed text is struck through."""
    kept = c.kind in ("merge", "scale")
    what = c.what
    if t["lang"] != "en":
        what = re.sub(r"^(.+): (\d+) sources, 1 story$", r"\1：\2 个来源，合并为 1 条", what)
    what = html.escape(what)
    if c.kind in ("number", "quote", "injection"):
        what = f"<s>{what}</s>"
    elif c.kind == "title":
        old, _, new = what.partition(" → ")
        what = f"<s>{old}</s> → {new}"
    why = t.get("why", {}).get(c.kind, c.explain)
    return (f'<li class="guard"><span class="mark {"ok" if kept else "cut"}">{"✓" if kept else "−"}</span><div>'
            f'<b>{t["kinds"][c.kind]}</b><span class="tag">{t["labels"][c.kind]}</span>'
            f'<p class="what">{what}</p><p class="why">{html.escape(why)}</p></div></li>')


def page(lang: str, commit: str, out: Path) -> str:
    t = TEXT[lang]
    checks, chat = run_demo(lang, out / "app")
    rows = "".join(guard_row(t, c) for c in checks)
    logo = (ROOT / "logo.svg").read_text()
    demo_cmd = "uvx factpack demo --open" + (" --lang zh" if lang == "zh" else "")
    n1, n2, n3 = t["nav"]
    up = "../" if lang == "zh" else ""
    here = f"{SITE}{'zh/' if lang == 'zh' else ''}"
    return f"""<!doctype html>
<html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title']}</title><meta name="description" content="{html.escape(t['sub'])}">
<meta property="og:title" content="FactPack: {html.escape(t['h1'])}"><meta property="og:description" content="{html.escape(t['sub'])}">
<meta property="og:image" content="https://raw.githubusercontent.com/Horace-Maxwell/factpack/main/docs/assets/social-preview.png">
<meta property="og:url" content="{here}"><link rel="canonical" href="{here}">
<link rel="alternate" hreflang="en" href="{SITE}"><link rel="alternate" hreflang="zh-CN" href="{SITE}zh/"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.ico"><link rel="stylesheet" href="{up}style.css">
</head><body>
<header class="top"><a class="brand" href="./">{logo}<span>FactPack</span></a>
<nav><a href="#app">{n1}</a><a href="#guards">{n2}</a><a href="#start">{n3}</a><a href="{REPO}">GitHub</a>
<a class="lang" href="{t['other']}">{t['other_label']}</a></nav></header>
<main>
<section class="hero"><h1>{t['h1']}</h1><p class="sub">{t['sub']}</p>
<p class="ctas"><a class="btn primary" href="app/">{t['cta']}</a><a class="btn" href="{REPO}">{t['cta2']}</a></p>
<p class="note">{t['note']}</p></section>
<section id="app"><iframe src="app/" title="{t['frame']}" loading="lazy"></iframe></section>
<section id="guards"><h2>{t['s2']}</h2><p class="lead">{t['s2d']}</p><ul class="guards">{rows}</ul></section>
<section id="chat"><h2>{t['s1']}</h2><p class="lead">{t['s1d']}</p>
<div class="chat"><div class="msg"><div class="who">{logo}<b>FactPack</b><span class="bot">BOT</span><small>9:00</small></div>
{"".join(f'<div class="body">{chat_html(m)}</div>' for m in chat)}</div></div></section>
<section id="start"><h2>{t['s3']}</h2><p class="lead">{t['s3d']}</p>
<pre><code>{demo_cmd}</code></pre>
<div class="agents"><div><b>{t['agent']}</b><pre><code>/plugin install factpack --marketplace Horace-Maxwell/factpack</code></pre></div>
<div><b>{t['agent2']}</b><pre><code>npx skills add Horace-Maxwell/factpack -g</code></pre></div></div></section>
</main>
<footer><p>{t['foot']}</p><p>Apache-2.0 · <a href="{REPO}">{REPO.removeprefix('https://')}</a> · {t['built']} <code>{commit[:7]}</code></p></footer>
</body></html>
"""


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
    commit = sys.argv[2] if len(sys.argv) > 2 else "local"
    for lang, folder in (("en", out), ("zh", out / "zh")):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(page(lang, commit, folder), encoding="utf-8")
    shutil.copy(ROOT / "style.css", out / "style.css")
    shutil.copy(ROOT.parent / "docs/assets/logo/favicon.ico", out / "favicon.ico")
    (out / ".nojekyll").write_text("")
    print(f"built {out}")


if __name__ == "__main__":
    main()
