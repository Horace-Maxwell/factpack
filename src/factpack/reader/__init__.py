"""The app: every edition this machine has written, in a private reader for your browser and phone.

`build` turns the saved digests into small files (one per day, an index, a search list and the links between a story's
days); `serve` shows them with the pages in app/ on this machine only, unless you ask for more. Nothing is uploaded, no
outside address is called, and all text is shown as text."""
from __future__ import annotations

import hmac
import json
import logging
import re
import secrets
import socket
import sys
from collections import Counter, defaultdict
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Iterator
from urllib.parse import parse_qs, urlsplit

from .. import __version__, interests
from ..config import Settings
from ..entities import known
from ..grounding import SENT_SPLIT
from ..i18n import lang_of
from ..memory import Memory, same_subject, terms
from ..render import safe_url, short_name
from ..util import atomic_write

log = logging.getLogger(__name__)
APP = Path(__file__).with_name("app")
FORMAT = 1           # raise it when the shape of the files changes: every day is then rebuilt
SAME_STORY = 0.27    # on real editions, 54 of 57 sampled links above this were the same story
STORY_DAYS = 14      # how far back a story is looked for
SHORT, MEDIUM = 5, 20
_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


# ------------------------------------------------------------------ building the files

def find_editions(root: Path) -> dict[str, Path]:
    """day → its digest: <root>/<day>/digest.json (how editions are written) or any <day>.json (an archive)."""
    out = {p.parent.name: p for p in root.glob("*/digest.json") if _DAY.fullmatch(p.parent.name)}
    return dict(sorted((out or {p.stem: p for p in root.rglob("*.json") if _DAY.fullmatch(p.stem)}).items()))


Proof = dict[str, list[Any]]  # sentence → [the source's line, which source, is it that source's headline]


def proofs(c: dict[str, Any], sources: list[dict[str, Any]]) -> Proof:
    """Where each checked sentence of a card comes from. The guards compare with the lead source's page and with every
    source's headline, written "Outlet: headline"; anything that is not a headline is a line of the lead's page."""
    out: Proof = {}
    for e in c.get("evidence") or []:
        line, sentence = str(e.get("source") or "").strip(), str(e.get("sentence") or "").strip()
        n = next((i for i, s in enumerate(sources) if line.startswith(f"{s.get('name')}: ")), None)
        if n is not None:
            line = line[len(str(sources[n].get("name"))) + 2:]
        else:
            n = next((i for i, s in enumerate(sources) if line and line == s.get("title")), None)
        if line and sentence:
            out[sentence] = [line, n or 0, int(n is not None)]
    return out


def marked(text: str, ev: Proof) -> list[list[Any]]:
    """`text` cut into [piece] or [piece, source line, which source, is it a headline]; joined, the pieces are the text."""
    out = [[piece, *ev.get(piece.strip(), [])] for piece in SENT_SPLIT.split(text or "") if piece]
    if len(out) > 1 and all(len(p) == 1 for p in out):  # checked as a whole, not sentence by sentence
        out = [[text, *ev.get(text.strip(), [])]]
    return out


def compact(c: dict[str, Any]) -> dict[str, Any]:
    """What the app shows of one card, without empty fields."""
    sources = [s for s in c.get("sources") or [] if safe_url(s.get("url", ""))]
    ev = proofs(c, sources)
    title = str(c.get("title_zh") or c.get("title") or "")
    about = f"{title} {c.get('lede') or ''}"
    out = {
        "id": str(c["id"]), "section": c.get("section"), "sub": c.get("subsection"), "sub_name": c.get("subsection_name"),
        "title": title, "title_src": ev.get(title.strip()), "original": c.get("title") if c.get("title") != title else None,
        "lede": c.get("lede"), "why": c.get("why"),
        **{k: marked(str(c.get(k) or ""), ev) for k in ("body", "context", "next")},
        "views": [[p.get("source") or "", *marked(str(p.get("view") or ""), ev)] for p in c.get("perspectives") or [] if isinstance(p, dict)],
        "quote": c.get("quote"), "quote_src": ev.get(str(c.get("quote") or "").strip()), "speaker": c.get("speaker"),
        "breaking": c.get("breaking"), "upgrade": c.get("upgrade"), "new": told_before(c)[2],
        "importance": c.get("importance") or 0, "published": c.get("published"), "cut": [[str(x).strip(), *why.split(": ", 1)] for x, why in
                zip(c.get("dropped_facts") or [], [*(c.get("dropped_why") or []), *[""] * 99])],
        "names": [name for name, pat in known().patterns if pat.search(about)],
        "sources": [{"name": short_name(str(s.get("name") or "")) or urlsplit(s["url"]).hostname, "url": safe_url(s["url"]),
                     "tier": s.get("tier")} for s in sources],
    }
    return {k: v for k, v in out.items() if v or k in ("id", "title", "section")}


_TOLD = re.compile(r"(\d\d-\d\d)(?: 已报道「| as “)(.+?)[」”](?:[；;] ?(?:新进展：|new: )(.+))?$")  # i18n's followup_* lines


def told_before(card: dict[str, Any]) -> tuple[str, str, str]:
    """(month-day, headline, what is new) from a card's follow-up line; "" for what it doesn't say."""
    line = str(card.get("followup") or "")
    if m := _TOLD.search(line):
        return m[1], m[2], m[3] or ""
    return "", "", "" if "已报道「" in line or "as “" in line else re.sub(r"^(延续：|Follow-up: )", "", line)


def text_of(card: dict[str, Any], *keys: str) -> str:
    return " ".join("".join(str(p[0]) for p in v) if isinstance(v := card.get(k) or "", list) else str(v) for k in keys)


def minutes(text: str) -> int:
    """Reading time: 500 Chinese characters or 230 words a minute."""
    cjk = len(re.findall(r"[\u3400-\u9fff\uac00-\ud7af\u3040-\u30ff]", text))
    return max(1, round(cjk / 500 + len(re.findall(r"[A-Za-z0-9][\w'’.,%-]*", text)) / 230))


def edition(d: dict[str, Any]) -> dict[str, Any]:
    """One day's file: the cards in reading order, the three lengths to read it in, and the wrap-up. The middle one has
    the most important stories, and the top two of every section however busy another one was."""
    cards = [compact(c) for c in d.get("cards", [])]
    by_id = {c["id"]: c for c in cards}
    guide = [{"id": str(g.get("id")), "line": str(g.get("judgment") or "")} for g in d.get("guide") or [] if str(g.get("id")) in by_id]
    top = sorted(cards, key=lambda c: -c["importance"])
    short = guide or [{"id": c["id"], "line": c.get("lede") or ""} for c in top[:SHORT]]
    lead, seen = dict.fromkeys(g["id"] for g in short), Counter[str]()
    for c in top:
        seen[c["section"]] += 1
        if seen[c["section"]] <= 2:
            lead[c["id"]] = None
    for c in top:
        if len(lead) < MEDIUM:
            lead[c["id"]] = None
    medium = [c["id"] for c in cards if c["id"] in lead]
    wrap, meta = d.get("wrap") or {}, d.get("meta") or {}
    closing = f"{wrap.get('take') or ''} " + " ".join(f"{n.get('value')} {n.get('what')}" for n in wrap.get("numbers") or [])
    return {
        "day": d["date"], "theme": d.get("theme") or "", "short": short, "medium": medium, "cards": cards,
        "minutes": [minutes(" ".join(f"{by_id[g['id']]['title']} {g['line']}" for g in short) + closing),
                    *(minutes(" ".join(text_of(c, "title", "body" if c.get("body") else "lede", "why") for c in cs) + closing)
                      for cs in ([by_id[i] for i in medium], cards))],
        "take": wrap.get("take") or "", "calendar": wrap.get("calendar") or [], "numbers": wrap.get("numbers") or [],
        "meta": {"written": meta.get("generated_at"), "sources": meta.get("sources_ok"), "items": meta.get("items_fresh"),
                 "cut": sum(len(c.get("cut", [])) for c in cards)},
    }


def _ref(where: tuple[str, str], card: dict[str, Any]) -> dict[str, str]:
    return {"day": where[0], "id": where[1], "title": card["title"]}


def link_days(digest: dict[str, Any], ed: dict[str, Any], before: list[tuple[str, dict[str, Any], dict[str, Any]]],
              bags: dict[str, list[Counter[str]]]) -> None:
    """Give each card the earlier days of its story, newest first: the one its follow-up line names, then the most
    similar cards about the same subject, then the rest of the closest one's story. `before` = (day, digest, edition) of
    the days to look in; `bags` remembers each day's terms between calls."""
    old = [(d, c) for d, dg, _ in before for c in dg.get("cards", [])]
    if not old:
        return
    done = {(d, c["id"]): c for d, _, e in before for c in e["cards"]}
    for d, dg, _ in before:
        if d not in bags:
            bags[d] = [terms(c) for c in dg.get("cards", [])]
    mem = Memory(old, [b for d, _, _ in before for b in bags[d]])
    for card, out in zip(digest.get("cards", []), ed["cards"]):
        day, head, _ = told_before(card)
        hits = [(d, str(c["id"])) for d, c in reversed(old) if head and d.endswith(day)
                and str(c.get("title_zh") or c.get("title")).startswith(head)][:1]
        hits += [(d, str(c["id"])) for _, d, c in mem.similar(card, k=6, floor=SAME_STORY) if same_subject(card, c)]
        past = {h: _ref(h, done[h]) for h in hits}
        if hits:  # the closest one's own story: what it continued, and what else continued it
            siblings = [_ref(k, c) for k, c in done.items() if any((e["day"], e["id"]) == hits[0] for e in c.get("earlier", []))]
            past |= {(e["day"], e["id"]): e for e in (*done[hits[0]].get("earlier", []), *siblings)}
        if past:
            out["earlier"] = [past[k] for k in sorted(past, reverse=True)][:12]


def _dump(path: Path, data: Any) -> None:
    atomic_write(path, json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def build(settings: Settings, editions: dict[str, Path], out: Path, static: bool = False) -> bool:
    """Write the app's files into `out`, redoing only days that are new or changed. True if anything changed.
    `static`: no server will be behind them, so the app doesn't ask for one."""
    state_file = out / "built.json"
    try:
        state = json.loads(state_file.read_text())
    except (OSError, ValueError):
        state = {}
    look = {"format": FORMAT, "engine": __version__, "language": lang_of(settings), "static": static}
    stamp = {day: [p.stat().st_mtime_ns, p.stat().st_size] for day, p in editions.items()}
    if state == {**look, "days": stamp} and (out / "index.json").exists():
        return False
    same = {k: state.get(k) for k in look} == look
    past: dict[str, Any] = state.get("days") or {}
    built: dict[str, dict[str, Any]] = {}
    digests: dict[str, dict[str, Any]] = {}
    bags: dict[str, list[Counter[str]]] = {}
    days = list(editions)
    fresh = False   # once a day is redone, later ones may continue its stories
    for i, day in enumerate(days):
        file = out / "days" / f"{day}.json"
        if same and not fresh and past.get(day) == stamp[day] and file.exists():
            built[day] = json.loads(file.read_text())
            continue
        fresh = True
        window = [d for d in days[max(0, i - STORY_DAYS):i]]
        try:
            for d in (*window, day):
                if d not in digests:
                    digests[d] = json.loads(editions[d].read_text(encoding="utf-8"))
            ed = edition(digests[day] | {"date": day})
            link_days(digests[day], ed, [(d, digests[d], built[d]) for d in window if d in built], bags)
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            log.warning("the app leaves out %s: its digest could not be read (%s)", day, e)
            digests.pop(day, None)
            continue
        for d in [d for d in digests if d < (window[0] if window else day)]:
            del digests[d]
            bags.pop(d, None)
        built[day] = ed
        _dump(file, ed)
    for f in (out / "days").glob("*.json"):
        if f.stem not in built:
            f.unlink()
    story: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)  # card → the rest of its story, as later cards found it
    names: Counter[str] = Counter()
    for day, ed in built.items():
        for c in ed["cards"]:
            names.update(c.get("names", []))
            days_of = [_ref((day, c["id"]), c), *c.get("earlier", [])]
            for e in days_of[1:]:
                story[f"{e['day']}/{e['id']}"].update({f"{x['day']}/{x['id']}": x for x in days_of if x is not e})
    keep = ("key", "name", "name_en")
    _dump(out / "search.json", [[day, c["id"], c["title"], c.get("lede", ""), c.get("original", ""), c.get("names", [])]
                                for day, ed in reversed(built.items()) for c in ed["cards"]])
    _dump(out / "stories.json", {k: list(v.values()) for k, v in story.items()})
    _dump(out / "index.json", {
        "brand": settings.raw.get("brand", "FactPack"), "note": (settings.raw.get("reader") or {}).get("note", ""), "engine": __version__, "language": lang_of(settings), "static": static,
        "sections": [{**{k: s[k] for k in keep if k in s}, "subs": [{k: x[k] for k in keep if k in x} for x in s.get("subsections", [])]}
                     for s in settings.sections],
        "days": [{"day": d, "theme": e["theme"], "stories": len(e["cards"])} for d, e in reversed(built.items())],
        "names": [n for n, _ in names.most_common(80)], "zh": known().zh})
    _dump(state_file, {**look, "days": {d: s for d, s in stamp.items() if d in built}})
    return True


def export(settings: Settings, editions: dict[str, Path], out: Path) -> None:
    """The whole app as plain files, for any static host. Everyone who can open that address can read it."""
    build(settings, editions, out / "data", static=True)
    for name, body in app_files():
        atomic_write(out / name, body)


def app_files() -> Iterator[tuple[str, bytes]]:
    for p in sorted(APP.iterdir()):
        if p.is_file() and not p.name.startswith("."):
            body = p.read_bytes()
            yield p.name, body.replace(b"__VERSION__", __version__.encode()) if p.name == "sw.js" else body


# ------------------------------------------------------------------ showing them

TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json",
         ".svg": "image/svg+xml", ".png": "image/png", ".webmanifest": "application/manifest+json"}
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; "
       "manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
MAX_BODY = 32_000


class Handler(BaseHTTPRequestHandler):
    """The app, its data, and the reader's choices. Only for the names this server goes by, so another website can't
    reach it through the reader's browser; from another device only with the key."""
    server_version, sys_version = "FactPack", ""
    protocol_version = "HTTP/1.1"

    def __init__(self, *a: Any, settings: Settings, root: Path, data: Path, hosts: set[str], key: str, **k: Any):
        self.settings, self.root, self.data, self.hosts, self.key = settings, root, data, hosts, key
        super().__init__(*a, **k)

    def log_message(self, *a: Any) -> None:
        pass

    def reply(self, status: int, body: bytes = b"", kind: str = "text/plain", **headers: str) -> None:
        self.send_response(status)
        for k, v in {"Content-Type": f"{kind}; charset=utf-8" if kind.startswith(("text/", "application/")) else kind,
                     "Content-Length": str(len(body)), "Cache-Control": "no-cache", "Content-Security-Policy": CSP,
                     "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
                     **{k.replace("_", "-"): v for k, v in headers.items()}}.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def allowed(self) -> bool:
        """Answers the request itself when it returns False."""
        host = (self.headers.get("Host") or "").strip().lower()
        name = host[1:].split("]")[0] if host.startswith("[") else host.rsplit(":", 1)[0] if ":" in host else host
        if name not in self.hosts:
            self.reply(421, b"FactPack does not answer to this name. Start it with --host NAME to allow it.")
            return False
        if not self.key or self.client_address[0] in ("127.0.0.1", "::1"):
            return True
        given = parse_qs(urlsplit(self.path).query).get("key", [""])[0]
        if given and hmac.compare_digest(given.encode(), self.key.encode()):  # keep it in a cookie, not in the address bar
            self.reply(303, Location="./", Set_Cookie=f"factpack={self.key}; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000")
            return False
        cookies = dict(c.strip().split("=", 1) for c in (self.headers.get("Cookie") or "").split(";") if "=" in c)
        if hmac.compare_digest(cookies.get("factpack", "").encode(), self.key.encode()):
            return True
        self.reply(403, b"Open the address with the key that `factpack open --lan` printed.")
        return False

    def do_GET(self) -> None:
        if not self.allowed():
            return
        path = urlsplit(self.path).path.lstrip("/") or "index.html"
        if path == "api/interests":
            who = interests.load(self.settings)
            return self.reply(200, json.dumps({"follow": who.follow, "hide": who.hide}).encode(), "application/json")
        if path == "data/index.json":  # a new edition shows up without a restart
            build(self.settings, find_editions(self.root), self.data)
        file = None
        if re.fullmatch(r"data/(index|search|stories|days/\d{4}-\d{2}-\d{2})\.json", path):
            file = self.data / path.removeprefix("data/")
        elif re.fullmatch(r"[\w-]+\.\w+", path):
            body = dict(app_files()).get(path)
            if body is not None:
                return self.reply(200, body, TYPES.get(Path(path).suffix, "application/octet-stream"))
        if file is None or not file.is_file():
            return self.reply(404, b"Not found")
        return self.reply(200, file.read_bytes(), "application/json")

    do_HEAD = do_GET

    def do_PUT(self) -> None:
        if not self.allowed():
            return
        size = self.headers.get("Content-Length") or ""
        # a JSON body and our own header: a page on another site can't send either without asking first, and we never agree
        if (urlsplit(self.path).path != "/api/interests" or not size.isdigit() or int(size) > MAX_BODY
                or self.headers.get("Content-Type") != "application/json" or self.headers.get("X-FactPack") != "1"):
            self.close_connection = True
            return self.reply(400, b"Bad request")
        try:
            data = json.loads(self.rfile.read(int(size)))
            who = interests.save(self.settings, data["follow"], data["hide"])
        except (ValueError, KeyError, TypeError):
            return self.reply(400, b"Bad request")
        return self.reply(200, json.dumps({"follow": who.follow, "hide": who.hide}).encode(), "application/json")


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request: Any, client_address: Any) -> None:
        if not isinstance(sys.exc_info()[1], ConnectionError):  # a page closed while it loads is not an error
            super().handle_error(request, client_address)


def lan_address() -> str:
    """This machine's address on the local network ("" when there is none). Nothing is sent."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return ""


def make_server(settings: Settings, root: Path, data: Path, port: int, lan: bool = False,
                hosts: tuple[str, ...] = (), ready: Callable[[], Any] = lambda: None) -> tuple[ThreadingHTTPServer, str, str]:
    """(server, its address on this machine, its address for other devices or ""). `ready` is called once the port is ours,
    before the editions are prepared."""
    names = {"localhost", "127.0.0.1", "::1", *(h.lower() for h in hosts)}
    key = ip = ""
    if lan:
        ip = lan_address()
        names |= {ip, socket.gethostname().lower()} - {""}
        kept = settings.data_dir / "reader.key"  # the same key every time, so a phone stays signed in
        if not kept.exists():
            atomic_write(kept, secrets.token_urlsafe(12))
            kept.chmod(0o600)
        key = kept.read_text().strip()
    handler = partial(Handler, settings=settings, root=root, data=data, hosts=names, key=key)
    server = Server(("0.0.0.0" if lan else "127.0.0.1", port), handler)  # first: a taken port should say so at once
    try:
        ready()
        build(settings, find_editions(root), data)
    except BaseException:
        server.server_close()
        raise
    port = server.server_address[1]
    return server, f"http://localhost:{port}/", f"http://{ip}:{port}/?key={key}" if ip else ""

