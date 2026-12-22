"""`factpack init`: a few questions, then an edition of your own. Also `factpack key`, which stores a model key.

The answers go to `settings.yaml` in the instance ($FACTPACK_INSTANCE, else $FACTPACK_HOME, else ~/.factpack), secrets to
the `.env` beside it. Running it again offers the earlier answers and keeps every other setting."""
from __future__ import annotations

import argparse
import contextlib
import getpass
import io
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml

from . import config, providers, sections
from .util import EXIT_LLM_ACCOUNT, EXIT_OK, EXIT_USAGE, ConfigError, load_yaml

OFFERED = ("world", "country", "business", "technology", "science", "health", "climate", "sport", "culture", "games", "ai-news", "ai")
FIRST = ("world", "country", "business", "technology", "science", "health")  # what someone who only presses Enter gets
LENGTHS = {"short": (10, 12), "medium": (20, 24), "long": (35, 44)}          # stories a day; for AI in depth, which counts by itself
SMALL = {"pool_per_section": 20, "editor_pool": 80}  # how much a model on this computer is asked to read
CHATS = {"discord": ("discord_webhook", ("FACTPACK_DISCORD_WEBHOOK_URL",)),
         "telegram": ("telegram", ("FACTPACK_TELEGRAM_BOT_TOKEN", "FACTPACK_TELEGRAM_CHAT_ID")),
         "feishu": ("feishu", ("FACTPACK_FEISHU_WEBHOOK_URL",)), "wecom": ("wecom", ("FACTPACK_WECOM_WEBHOOK_URL",)),
         "dingtalk": ("dingtalk", ("FACTPACK_DINGTALK_WEBHOOK_URL",))}

ALSO = {"短": "short", "中": "medium", "长": "long", "无": "none", "不用": "none", "飞书": "feishu", "企业微信": "wecom", "钉钉": "dingtalk"}

SAY = {
    "hello": ("FactPack setup. Enter keeps the answer in [brackets]. Run it again whenever you want to change something.",
              "FactPack 设置。直接按回车就用方括号里的答案；以后想改，再运行一次就行。"),
    "sections": ("\nWhat should be in your brief?", "\n早报里要有什么？"),
    "sections_how": ("Numbers or names, separated by commas. Add any country or topic in words; give a topic its own\n"
                     "websites after a colon (climbing: ukclimbing.com), or it gets headlines from a news search.",
                     "填编号或名称，用逗号分开。可以直接写任何国家或话题；在话题后面用冒号写上它的网站\n"
                     "（攀岩: ukclimbing.com），否则只有新闻搜索里的标题。"),
    "in_depth": ("AI in depth: 22 sub-sections, the edition FactPack began as", "AI 深度版：22 个子栏目，FactPack 最初的样子"),
    "about": ("\nOne line about you, to decide what counts as important (optional)", "\n用一句话介绍自己，用来判断什么对你重要（可不填）"),
    "follow": ("Names or topics you never want to miss, separated by commas (optional)", "绝不想错过的人名或话题，用逗号分开（可不填）"),
    "hide": ("Names or topics to leave out (optional)", "不想看到的人名或话题（可不填）"),
    "length": ("\nHow long? short (10 stories), medium (20) or long (35)", "\n要多长？short（10 条）、medium（20 条）、long（35 条）"),
    "model": ("\nWhich model writes it?", "\n用哪个模型来写？"),
    "free": ("free", "免费"), "ready": ("ready", "已就绪"),
    "ollama_off": ("Ollama isn't running here. Install it from https://ollama.com, run `ollama pull {m}`, then `factpack run --now`.",
                   "没有找到正在运行的 Ollama。先从 https://ollama.com 安装，运行 `ollama pull {m}`，再运行 `factpack run --now`。"),
    "pick": ("Service", "服务"), "ollama_model": ("Model", "模型"),
    "key": ("Paste your {p} key (hidden; get one at {u}), or Enter to add it later", "粘贴你的 {p} 密钥（不会显示；在 {u} 获取），或按回车以后再加"),
    "key_try": ("Trying it…", "正在试用……"), "key_ok": ("It works.", "可以使用。"),
    "key_bad": ("That didn't work: {e}", "没有成功：{e}"),
    "chat": ("\nYou read it in the app on this computer. Send it to a chat as well? discord, telegram, feishu, wecom, dingtalk, or none",
             "\n早报在本机的应用里阅读。要不要也发到聊天软件？discord、telegram、feishu、wecom、dingtalk，或 none"),
    "chat_value": ("{n} (hidden)", "{n}（不会显示）"),
    "time": ("Ready by, in {tz}", "几点前准备好（时区 {tz}）"),
    "saved": ("\nSaved in {d}: {n} stories a day at most, from {f} feeds.", "\n已保存到 {d}：每天最多 {n} 条，来自 {f} 个信息源。"),
    "daily": ("\nWrite one every morning on this computer? It adds a background job; `factpack schedule uninstall` removes it",
              "\n每天早上在这台电脑上自动写一份？会添加一个后台任务，用 `factpack schedule uninstall` 移除"),
    "now": ("Write today's edition now? It takes a few minutes", "现在就写今天的早报？需要几分钟"),
    "no_answer": ("\n{p} didn't answer: {e}\nYour settings are saved. Once that is sorted out, `factpack run --now` writes today's edition.",
                  "\n{p} 没有响应：{e}\n设置已经保存。解决之后，用 `factpack run --now` 写今天的早报。"),
    "written": ("\nWritten. `factpack open` shows it whenever you like.", "\n写好了。随时可以用 `factpack open` 打开。"),
    "later": ("When you are ready: `factpack run --now` writes an edition, `factpack open` shows it.",
              "准备好之后：`factpack run --now` 写一份早报，`factpack open` 打开阅读。"),
    "no_key": ("There is no key for {p} yet: run `factpack key {p}`.", "还没有 {p} 的密钥：运行 `factpack key {p}`。"),
    "no_feed": ("{s}: no feed found there, so it is left out", "{s}：没有找到订阅源，先不加"),
    "bad": ("Please answer with one of: {o}", "请从这些里选一个：{o}"),
    "local_slow": ("On this computer an edition can take half an hour or more.", "在本机运行，一份可能要半小时以上。"),
}


# ------------------------------------------------------------------ where things are

def home() -> Path:
    """The folder setup writes to; the same one `config.instance_dir` then reads."""
    if v := os.environ.get("FACTPACK_INSTANCE") or os.environ.get("FACTPACK_HOME"):
        return config.expand(v)
    return config.USER_HOME


def local_zone() -> str:
    tz = os.environ.get("TZ", "").lstrip(":")
    if not tz:
        try:
            tz = os.readlink("/etc/localtime").split("zoneinfo/")[-1]
        except OSError:
            tz = ""
    try:
        return str(ZoneInfo(tz)) if tz else "UTC"
    except (ZoneInfoNotFoundError, ValueError):
        return "UTC"


def country_of(tz: str) -> str:
    """The country a timezone is in, as a lower-case code ("Europe/London" → "gb"), or ""."""
    for table in ("/usr/share/zoneinfo/zone.tab", "/usr/share/zoneinfo/zone1970.tab"):
        try:
            for line in Path(table).read_text(encoding="utf-8").splitlines():
                cols = line.split("\t")
                if len(cols) > 2 and not line.startswith("#") and cols[2] == tz:
                    return cols[0].split(",")[0].lower()
        except OSError:
            continue
    return ""


def is_time(text: str) -> bool:
    return bool(re.fullmatch(r"([01]?\d|2[0-3]):[0-5]\d", text))


def save_env(path: Path, values: dict[str, str]) -> None:
    """Set KEY=value lines in a private .env, leaving the rest of the file as it is."""
    old = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    lines = [x for x in old if x.split("=", 1)[0].removeprefix("export ").strip() not in values]
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("\n".join([*lines, *(f"{k}={v}" for k, v in values.items())]) + "\n")
    path.chmod(0o600)
    os.environ.update(values)


def save_settings(path: Path, new: dict[str, Any]) -> None:
    """Merge the answers into settings.yaml. A file that was there is kept beside it, comments and all."""
    old = (load_yaml(path) or {}) if path.exists() else {}
    if path.exists():
        path.with_suffix(".yaml.bak").write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    merged = config.deep_merge(old, new)
    was = old.get("llm") or {}
    if (was.get("provider"), was.get("model")) != (new["llm"]["provider"], new["llm"].get("model")):  # its models belong to another service
        merged["llm"] = new["llm"] | {k: v for k, v in was.items() if k not in new["llm"] and not k.endswith("model")}
    if "selection" not in new and {k: (old.get("selection") or {}).get(k) for k in SMALL} == SMALL:  # no longer a local model
        merged["selection"] = {k: v for k, v in old["selection"].items() if k not in SMALL}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# Written by `factpack init`; edit it freely, or run it again. Every setting there is:\n"
                    "# https://github.com/Horace-Maxwell/factpack/blob/main/docs/configuration.md\n"
                    + yaml.safe_dump(merged, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")


# ------------------------------------------------------------------ the sections

def _slug(text: str, taken: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    base = base if re.match(r"[a-z]", base) else f"topic-{base}".strip("-")
    key, n = base, 2
    while key in taken or key in sections.LIVES_IN or key == "drop":
        key, n = f"{base}-{n}", n + 1
    return key


def parse_sections(text: str, menu: list[str], known: dict[str, dict[str, Any]], lang: str = "en") -> list[dict[str, Any]]:
    """"1, science, France, climbing: ukclimbing.com" → section entries. `menu` is what the numbers stand for."""
    names = {str(s.get(f)).lower(): k for k, s in known.items() for f in ("name", "name_en") if s.get(f)}
    names |= {k: k for k in known} | {k.removeprefix("country-"): k for k in known if k.startswith("country-")}
    names |= {"ai": "ai-news", "uk": "country-gb", "usa": "country-us", "news": "world", "sports": "sport", "business": "business"}
    names |= {n.removeprefix("the "): k for n, k in list(names.items())}
    out: list[dict[str, Any]] = []
    for part in re.split(r"[,，、\n]", text):
        topic, _, sites = part.strip().partition(":") if ":" in part else part.strip().partition("：")
        topic = topic.strip()
        if not topic:
            continue
        if topic.isdigit() and 1 <= int(topic) <= len(menu):
            key = menu[int(topic) - 1]
        else:
            key = topic if topic in known and topic != "ai" else names.get(topic.lower().removeprefix("the "), "")
        if key:
            entry = {"key": key}
        elif topic.isdigit():
            raise ValueError(f"{topic} is not in the list (1-{len(menu)})")
        else:
            entry = {"key": _slug(topic, {e["key"] for e in out} | set(known)), "name": topic[0].upper() + topic[1:],
                     "desc": f"关于{topic}的新闻" if lang == "zh" else f"News about {topic}", "search": topic}
        if sites.split():
            entry["sites"] = sites.split()
        if entry["key"] not in {e["key"] for e in out}:
            out.append(entry)
    return out


def with_quotas(entries: list[dict[str, Any]], known: dict[str, dict[str, Any]], length: str) -> list[dict[str, Any]]:
    """Share the day's stories out in the proportions the catalogue suggests, with at least two for every section."""
    total, deep = LENGTHS[length]
    weight = {e["key"]: known.get(e["key"], {}).get("quota", sections.DEFAULT_QUOTA) for e in entries if e["key"] != "ai"}
    share = {k: max(2, round(total * w / sum(weight.values()))) for k, w in weight.items()}
    return [{**e, "quota": deep if e["key"] == "ai" else share[e["key"]]} for e in entries]


def length_of(entries: list[dict[str, Any]]) -> str:
    """Which length an earlier answer was, from the stories it asks for."""
    total = sum(e.get("quota", 0) for e in entries if e["key"] != "ai")
    return min(LENGTHS, key=lambda k: abs(LENGTHS[k][0] - total)) if total else "medium"


def add_sites(folder: Path, entries: list[dict[str, Any]], lang: str, tell: Any) -> None:
    """Find the feed of each website given for a topic and list it in sources.yaml."""
    from .evolve import _probe_feed, find_feed
    path, found = folder / "sources.yaml", []
    for e in entries:
        for site in e.pop("sites", []):
            dom = re.sub(r"^https?://(www\.)?|/.*$", "", site.strip().lower())
            own = site if site.startswith("https://") and _probe_feed(site)[0] else ""  # the address of a feed itself
            feed = (own, dom) if own else find_feed(dom)
            if feed is None:
                tell("no_feed", s=dom)
                continue
            e.pop("search", None)
            found.append({"id": re.sub(r"[^a-z0-9]+", "-", f"{e['key']}-{dom}"), "name": feed[1][:60] or dom, "url": feed[0],
                          "section": e["key"], "tier": "editorial", "lang": lang, "priority": 8})
    if found:
        old = (load_yaml(path) or []) if path.exists() else []
        urls = {x["url"] for x in found}
        path.write_text(yaml.safe_dump([x for x in old if x.get("url") not in urls] + found, allow_unicode=True, sort_keys=False), encoding="utf-8")


# ------------------------------------------------------------------ the conversation

class Talk:
    def __init__(self, ask: bool, lang: str = "en"):
        self.ask_, self.lang = ask, lang

    def text(self, key: str, **kw: Any) -> str:
        s = SAY[key][self.lang == "zh"]
        return s.format(**kw) if kw else s

    def tell(self, key: str, **kw: Any) -> None:
        print(self.text(key, **kw), flush=True)

    def ask(self, key: str, default: str = "", options: Any = (), **kw: Any) -> str:
        """The answer, or `default` for Enter; "-" empties an optional answer. `options`: the words to choose from (their
        first letters are enough), or a function that accepts an answer. Without questions, always the default."""
        while self.ask_:
            got = input(f"{self.text(key, **kw)}{f' [{default}]' if default else ''}: ").strip()
            got = "" if got == "-" else got or default
            if callable(options):
                if options(got):
                    return got
                self.tell("bad", o=default)
                continue
            if not options:
                return got
            fits = [o for o in options if o.lower().startswith(ALSO.get(got, got).lower())] if got else []
            if len(fits) == 1 or got.lower() in options:
                return got.lower() if got.lower() in options else fits[0]
            self.tell("bad", o=", ".join(options))
        return default

    def yes(self, key: str, default: bool = True) -> bool:
        if not self.ask_:
            return default
        got = input(f"{self.text(key)} [{'Y/n' if default else 'y/N'}]: ").strip().lower()
        return default if not got else got[0] in "y是好"

    def secret(self, key: str, **kw: Any) -> str:
        return getpass.getpass(f"{self.text(key, **kw)}: ").strip() if self.ask_ else ""


def try_model(llm: dict[str, Any]) -> str:
    """One tiny request with these settings; "" when it works, else what went wrong."""
    from .llm import LLM
    base = load_yaml(config.DEFAULTS_DIR / "settings.yaml")
    full = config.deep_merge(config.model_service(base, {"llm": dict(llm)}), {"llm": llm})
    full["llm"].update(attempts=1, timeout=min(120, full["llm"]["timeout"]), fallback_model="")
    log = logging.getLogger("factpack.llm")
    log.setLevel(logging.ERROR)  # what went wrong is said once, by the caller
    try:
        got = LLM(config.Settings(raw=full, sources=[])).json("card", "You reply with JSON only.", 'Reply with exactly {"ok": true}', max_tokens=200)
        return "" if isinstance(got, dict) and got else f"it answered {str(got)[:80]!r}"
    except Exception as e:  # noqa: BLE001 - whatever it was, the reader should see it and choose
        return str(e).removeprefix("card failed after fallbacks: ")[:200]
    finally:
        log.setLevel(logging.NOTSET)


def choose_model(talk: Talk, args: argparse.Namespace, now: dict[str, Any], env: dict[str, str]) -> dict[str, Any]:
    local = providers.installed()
    names = list(providers.KNOWN)
    ready = [n for n in names if (local if n == "ollama" else providers.has_key(n))]
    default = args.provider or now.get("provider") or (ready[0] if ready else names[0])
    if talk.ask_ and not args.provider:
        talk.tell("model")
        for n in names:
            p = providers.KNOWN[n]
            tags = [talk.text(x) for x, on in (("free", p.get("free")), ("ready", n in ready)) if on]
            print(f"  {n:<11} {p['note_zh' if talk.lang == 'zh' else 'note']}{f' ({", ".join(tags)})' if tags else ''}")
        default = talk.ask("pick", default, names)
    name = default
    if name not in providers.KNOWN and not providers.has_key(name):
        raise ConfigError(f"unknown model service {name!r}: use one of {', '.join(names)}")
    out: dict[str, Any] = {"provider": name}
    if args.model or (now.get("provider") == name and now.get("model")):
        out["model"] = args.model or now["model"]
    if providers.about(name).get("local"):
        if not out.get("model") and (best := providers.best_local(local or [])):
            out["model"] = best
        if local and talk.ask_ and not args.model:
            print("  " + ", ".join(m["name"] for m in local))
            out["model"] = talk.ask("ollama_model", out.get("model", ""), [m["name"].lower() for m in local])
        if local is None:
            talk.tell("ollama_off", m=out.get("model") or providers.KNOWN["ollama"]["llm"]["card_model"])
        talk.tell("local_slow")
    elif not providers.has_key(name):
        while key := talk.secret("key", p=providers.about(name).get("label", name), u=providers.about(name).get("key_page", "")):
            os.environ[providers.key_names(name)[0]] = key
            talk.tell("key_try")
            if not (wrong := try_model(out)):
                talk.tell("key_ok")
                env[providers.key_names(name)[0]] = key
                break
            os.environ.pop(providers.key_names(name)[0], None)
            talk.tell("key_bad", e=wrong)
    return out


def key_cmd(args: argparse.Namespace) -> int:
    """Ask for a model key without showing it, try it, and store it in the private .env."""
    s = config.load()
    name = args.provider or s["llm"]["provider"]
    talk = Talk(True, "zh" if (s.raw.get("output") or {}).get("language") == "zh" and (home() / "settings.yaml").exists() else "en")
    key = talk.secret("key", p=providers.about(name).get("label", name), u=providers.about(name).get("key_page", ""))
    if not key:
        return EXIT_USAGE
    var = providers.key_names(name)[0]
    before = os.environ.get(var)
    os.environ[var] = key
    talk.tell("key_try")
    mine = s["llm"] if s["llm"]["provider"] == name else {"provider": name}
    if wrong := try_model(dict(mine)):
        talk.tell("key_bad", e=wrong)
        os.environ.pop(var) if before is None else os.environ.update({var: before})
        return EXIT_USAGE
    save_env(home() / ".env", {var: key})
    talk.tell("key_ok")
    return EXIT_OK


def init_cmd(args: argparse.Namespace) -> int:
    folder = home()
    config.load_env_file()
    now = (load_yaml(folder / "settings.yaml") or {}) if (folder / "settings.yaml").exists() else {}
    asks = not args.yes and sys.stdin.isatty()
    zh = "zh" in (os.environ.get("LC_ALL") or os.environ.get("LANG") or "")
    lang = args.language or (now.get("output") or {}).get("language") or ("zh" if zh else "en")
    talk = Talk(asks, lang)
    talk.tell("hello") if asks else None
    if asks and not args.language:
        got = input(f"\nLanguage / 语言: en, zh [{lang}]: ").strip().lower()
        talk.lang = lang = "zh" if got.startswith(("zh", "中")) else "en" if got.startswith("en") else lang

    known = sections.catalogue()
    tz = args.timezone or now.get("timezone") or local_zone()
    try:
        ZoneInfo(tz)
    except (ZoneInfoNotFoundError, ValueError):
        raise ConfigError(f"{tz!r} is not a timezone name, e.g. Europe/London") from None
    mine = f"country-{country_of(tz)}"
    menu = [k if k != "country" else mine for k in OFFERED if k != "country" or mine in known]
    before = [e if isinstance(e, dict) else {"key": e} for e in now.get("sections") or []]
    default = ", ".join(e.get("name") or e["key"] for e in before) or ", ".join(
        str(menu.index(k) + 1) if asks else k for k in (mine if x == "country" else x for x in FIRST) if k in menu)
    if asks and not args.sections:
        talk.tell("sections")
        label = "name" if lang == "zh" else "name_en"
        for n, k in enumerate(menu, 1):
            print(f"  {n:>2}  {talk.text('in_depth') if k == 'ai' else known[k].get(label) or known[k]['name']}")
        talk.tell("sections_how")
    while True:
        text = args.sections or (input(f"[{default}]: ").strip() if asks else "") or default
        try:
            chosen = parse_sections(text, menu, known, lang)
            break
        except ValueError as e:
            if args.sections or not asks:
                raise ConfigError(f"sections: {e}") from None
            print(e)
    kept = {e["key"]: e for e in before}
    chosen = [{**kept[e["key"]], **({"sites": e["sites"]} if "sites" in e else {})} if e["key"] in kept else e for e in chosen]
    if not chosen:
        raise ConfigError("an edition needs at least one section")

    reader = now.get("reader") or {}

    def words(v: Any) -> list[str]:
        return [x.strip() for x in re.split(r"[,，、]", v) if x.strip()] if isinstance(v, str) else list(v or [])

    about = args.about if args.about is not None else talk.ask("about", reader.get("about", ""))
    follow = words(args.follow if args.follow is not None else talk.ask("follow", ", ".join(words(reader.get("follow")))))
    hide = words(args.hide if args.hide is not None else talk.ask("hide", ", ".join(words(reader.get("hide")))))
    length = args.length or talk.ask("length", length_of(before), tuple(LENGTHS))
    secrets: dict[str, str] = {}
    llm = choose_model(talk, args, now.get("llm") or {}, secrets)
    delivery: dict[str, Any] = {"app": True}
    on = next((c for c, (block, _) in CHATS.items() if ((now.get("delivery") or {}).get(block) or {}).get("enabled")), "none")
    chat = args.chat or talk.ask("chat", on, (*CHATS, "none"))
    if chat == "none" and on != "none":
        delivery[CHATS[on][0]] = {"enabled": False}
    if chat != "none":
        block, names = CHATS[chat]
        delivery[block] = {"enabled": True}
        for n in names:
            if not os.environ.get(n) and (v := talk.secret("chat_value", n=n)):
                secrets[n] = v
    at = args.time or talk.ask("time", (now.get("delivery") or {}).get("send_at") or "07:30", is_time, tz=tz)
    if not is_time(at):
        raise ConfigError(f"{at!r} is not a time: use HH:MM, e.g. 07:30")
    minutes = max(0, int(at[:-3]) * 60 + int(at[-2:]) - (90 if providers.about(llm["provider"]).get("local") else 30))
    folder.mkdir(parents=True, exist_ok=True)
    add_sites(folder, chosen, lang, talk.tell)
    save_settings(folder / "settings.yaml", {
        "output": {"language": lang}, "timezone": tz, "sections": with_quotas(chosen, known, length),
        "reader": {"about": about, "follow": follow, "hide": hide}, "llm": llm,
        **({"selection": SMALL} if providers.about(llm["provider"]).get("local") else {}),
        "delivery": {"send_at": at.zfill(5), **delivery}, "schedule": {"prepare_at": f"{minutes // 60:02d}:{minutes % 60:02d}"}})
    if secrets:
        save_env(folder / ".env", secrets)
    s = config.load()  # the file that was just written, read the way every run reads it
    talk.tell("saved", d=folder, n=sum(x["quota"] for x in s.sections), f=sum(x.enabled for x in s.sources))
    ready = providers.has_key(s["llm"]["provider"]) and not (providers.about(s["llm"]["provider"]).get("local") and providers.installed() is None)
    if not ready and not providers.about(s["llm"]["provider"]).get("local"):
        talk.tell("no_key", p=s["llm"]["provider"])
    if args.schedule or (asks and talk.yes("daily", False)):
        from . import ops
        try:
            print(ops.install_schedule(s))
        except ConfigError as e:
            print(e)
    if ready and (args.now or (asks and talk.yes("now"))):
        from . import cli, run
        if wrong := try_model(dict(s["llm"])):  # before fetching all the news for nothing
            talk.tell("no_answer", p=providers.about(s["llm"]["provider"]).get("label", s["llm"]["provider"]), e=wrong)
            return EXIT_LLM_ACCOUNT
        for h in logging.getLogger().handlers:
            h.setFormatter(logging.Formatter("  %(message)s"))
        with contextlib.redirect_stdout(io.StringIO()):  # the run's own report is for schedulers
            rc, report = run.reconcile(s, ignore_schedule=True)
        if rc != EXIT_OK:
            print(report.get("error") or report.get("kind") or report, file=sys.stderr)
            return rc
        talk.tell("written")
        return cli.serve(s, s.data_dir / "out", s.data_dir / "reader", 8017) if asks else EXIT_OK
    talk.tell("later")
    return EXIT_OK


def add_parsers(sub: Any) -> None:
    i = sub.add_parser("init", help="set up your own brief: a few questions, then today's edition")
    i.add_argument("--yes", action="store_true", help="ask nothing: use these options, earlier answers and defaults")
    i.add_argument("--language", choices=["en", "zh"])
    i.add_argument("--sections", help='e.g. "world, country-gb, science, climbing: ukclimbing.com"')
    i.add_argument("--about", help="one line about the reader")
    i.add_argument("--follow", help="names or topics never to miss, separated by commas")
    i.add_argument("--hide", help="names or topics to leave out, separated by commas")
    i.add_argument("--length", choices=list(LENGTHS), help="10, 20 or 35 stories a day")
    i.add_argument("--provider", help=f"model service: {', '.join(providers.KNOWN)}")
    i.add_argument("--model", help="use this model for everything instead of the service's usual ones")
    i.add_argument("--chat", choices=[*CHATS, "none"], help="also send it to this chat")
    i.add_argument("--time", help="ready by, HH:MM")
    i.add_argument("--timezone", help="e.g. Europe/London (default: this computer's)")
    i.add_argument("--schedule", action="store_true", help="also install the daily job")
    i.add_argument("--now", action="store_true", help="also write today's edition")
    i.set_defaults(func=init_cmd)
    k = sub.add_parser("key", help="store a model key: asks for it without showing it, and tries it")
    k.add_argument("provider", nargs="?", choices=list(providers.KNOWN))
    k.set_defaults(func=key_cmd)
