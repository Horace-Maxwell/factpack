"""The app (reader/): what it shows of an edition, how a story's days are linked, and who may reach it. And the
reader's own choices (interests.py), which it edits."""
import http.client
import json
import shutil
import socket
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path

import pytest

from factpack import config, demo, interests, reader
from factpack.fetch import Item
from factpack.process import Cluster

DAY = "2026-11-26"


@pytest.fixture(scope="module", params=["en", "zh"])
def shown(request, tmp_path_factory):
    """(settings, app folder) of the demo's four editions, exported as plain files."""
    out = tmp_path_factory.mktemp("demo")
    s = demo.settings_for(out, request.param)
    digest, _ = demo.edition_of(s, demo.load_fixture(request.param), out)
    (out / DAY / "digest.json").write_text(json.dumps(digest, ensure_ascii=False))
    demo.write_earlier(s, out, request.param)
    reader.export(s, reader.find_editions(out), out / "app")
    return s, out / "app"


def data(app, name):
    return json.loads((app / "data" / f"{name}.json").read_text())


def card_about(ed, word):
    return next(c for c in ed["cards"] if word in c["title"])


# ---- what it shows

def test_every_day_is_there_newest_first(shown):
    index = data(shown[1], "index")
    assert [d["day"] for d in index["days"]] == [DAY, "2026-11-25", "2026-11-24", "2026-11-23"]
    assert index["static"] and index["note"], "a copy without a server says so, and the demo says its news is invented"


def test_a_tick_points_at_the_line_of_the_right_source(shown):
    ed = data(shown[1], f"days/{DAY}")
    orca = card_about(ed, "Orca-3")
    pieces = [p for p in orca["body"] if len(p) > 1]
    assert pieces, "checked sentences carry their source line"
    text, line, source, is_headline = next(p for p in pieces if "41" in p[0])
    assert "41 days" in line and orca["sources"][source]["name"] == "Northwind Labs Blog" and not is_headline
    digest = json.loads((shown[1].parent / DAY / "digest.json").read_text())
    whole = {c["id"]: c["body"] for c in digest["cards"]}
    assert all("".join(p[0] for p in c.get("body", [])) == whole[c["id"]] for c in ed["cards"]), "cutting it into pieces loses nothing"


def test_a_story_opens_to_its_earlier_days(shown):
    ed, stories = data(shown[1], f"days/{DAY}"), data(shown[1], "stories")
    lumen = card_about(ed, "Lumen Robotics")
    assert [e["day"] for e in lumen["earlier"]] == ["2026-11-24", "2026-11-23"]
    for e in lumen["earlier"]:  # whichever day it is opened from, the reader sees the same story
        others = {x["day"] for x in stories[f"{e['day']}/{e['id']}"]}
        assert others == {DAY, "2026-11-24", "2026-11-23"} - {e["day"]}
    assert "earlier" not in card_about(ed, "SWiSA"), "a new story has no past"


def test_a_cut_sentence_is_kept_with_its_reason(shown):
    arden = card_about(data(shown[1], f"days/{DAY}"), "Arden Motors")
    assert len(arden["cut"]) == 1 and arden["cut"][0][1:] == ["number", "48%"]
    assert "48%" not in reader.text_of(arden, "title", "lede", "body", "why")


def test_lengths_grow_and_cover_every_section():
    card = {"title": "x", "lede": "", "body": "word " * 60, "sources": []}
    cards = [{**card, "id": f"a{i}", "section": "ai", "importance": 9 - i / 10} for i in range(30)]
    cards += [{**card, "id": f"w{i}", "section": "global", "importance": 3} for i in range(3)]
    ed = reader.edition({"date": DAY, "cards": cards})
    assert len(ed["short"]) == reader.SHORT and len(ed["medium"]) == reader.MEDIUM
    assert {"w0", "w1"} <= set(ed["medium"]) and ed["minutes"] == sorted(ed["minutes"])


@pytest.mark.parametrize("line, told", [
    ("Follow-up: 11-24 as “Lumen in talks”; new: the round closed", ("11-24", "Lumen in talks", "the round closed")),
    ("延续：11-24 已报道「Lumen 洽谈融资」；新进展：融资完成", ("11-24", "Lumen 洽谈融资", "融资完成")),
    ("延续：11-24 已报道「Lumen 洽谈融资」", ("11-24", "Lumen 洽谈融资", "")),
    ("延续：融资完成", ("", "", "融资完成")), ("", ("", "", ""))])
def test_follow_up_lines_are_read_back(line, told):
    assert reader.told_before({"followup": line}) == told


def test_only_what_changed_is_rebuilt(tmp_path):
    s = demo.settings_for(tmp_path, "en")
    demo.write_earlier(s, tmp_path, "en")
    eds, out = reader.find_editions(tmp_path), tmp_path / "app"
    assert reader.build(s, eds, out) and not reader.build(s, eds, out)
    first = out / "days/2026-11-23.json"
    was = first.stat().st_mtime_ns
    (tmp_path / "2026-11-25/digest.json").write_text("{ not json")
    assert reader.build(s, eds, out) and first.stat().st_mtime_ns == was
    assert not (out / "days/2026-11-25.json").exists(), "a damaged edition is left out, the others still open"
    assert [d["day"] for d in json.loads((out / "index.json").read_text())["days"]] == ["2026-11-24", "2026-11-23"]


def test_links_that_are_not_web_pages_never_reach_the_app():
    c = {"id": "a", "title": "x", "section": "ai", "sources": [{"name": "Bad", "url": "javascript:alert(1)"}, {"name": "Good", "url": "https://good.example/x"}]}
    assert [s["name"] for s in reader.compact(c)["sources"]] == ["Good"]


def test_the_app_asks_nobody_else_and_writes_text_as_text():
    js = (reader.APP / "app.js").read_text()
    assert not [w for w in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(") if w in js]
    for f in ("app.js", "app.css", "index.html", "sw.js"):
        text = (reader.APP / f).read_text().replace("http://www.w3.org/2000/svg", "")
        assert "http://" not in text and "https://" not in text, f"{f} names an outside address"


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
@pytest.mark.parametrize("name", ["app.js", "sw.js"])
def test_scripts_parse(name):
    subprocess.run(["node", "--check", str(reader.APP / name)], check=True, capture_output=True)


# ---- who may reach it

@pytest.fixture
def ask(tmp_path):
    """ask(method, path, headers, body) → (status, headers, body) from a running app; ask.key when started for the network."""
    s = demo.settings_for(tmp_path, "en")
    demo.write_earlier(s, tmp_path, "en")
    server, _, _ = reader.make_server(s, tmp_path, tmp_path / "app", 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    def call(method, path, headers=None, body=None):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.request(method, path, body, {"Host": f"localhost:{port}", **(headers or {})})
        r = c.getresponse()
        return r.status, dict(r.getheaders()), r.read()
    call.settings, call.handler = s, server.RequestHandlerClass
    yield call
    server.shutdown()
    server.server_close()


def test_it_serves_the_app_and_nothing_else(ask):
    status, head, body = ask("GET", "/")
    assert status == 200 and b"app.js" in body and "default-src 'none'" in head["Content-Security-Policy"]
    assert ask("GET", "/data/days/2026-11-24.json")[0] == 200
    for path in ("/data/built.json", "/../interests.json", "/data/../../2026-11-24/digest.json", "/data/days/..%2f..%2fx.json", "/__init__.py", "/app/"):
        assert ask("GET", path)[0] == 404, path


def test_a_page_closed_while_it_loads_leaves_no_error_trace(capsys):
    server = reader.Server(("127.0.0.1", 0), None)
    try:
        for error, shown in ((BrokenPipeError(), False), (ConnectionResetError(), False), (ValueError("a real one"), True)):
            try:
                raise error
            except Exception:
                server.handle_error(None, ("127.0.0.1", 1))
            assert ("Traceback" in capsys.readouterr().err) == shown
    finally:
        server.server_close()


def test_a_taken_port_says_so_before_any_work(tmp_path, capsys):
    from factpack.cli import EXIT_USAGE, serve
    s = demo.settings_for(tmp_path, "en")
    with socket.create_server(("127.0.0.1", 0)) as taken:
        assert serve(s, tmp_path, tmp_path / "app", taken.getsockname()[1], browser=False) == EXIT_USAGE
    assert "already open" in capsys.readouterr().err and not (tmp_path / "app").exists()


def test_another_website_cannot_read_or_change_it(ask):
    assert ask("GET", "/data/index.json", {"Host": "evil.example"})[0] == 421, "a name that was pointed at this machine"
    ok = {"Content-Type": "application/json", "X-FactPack": "1"}
    choice = json.dumps({"follow": ["Kestrel", "kestrel", ""], "hide": []})
    assert ask("PUT", "/api/interests", {"Content-Type": "application/json"}, choice)[0] == 400
    assert ask("PUT", "/api/interests", {**ok, "Content-Type": "text/plain"}, choice)[0] == 400
    assert ask("PUT", "/api/interests", ok, "[" * 40_000)[0] == 400
    assert ask("PUT", "/api/interests", ok, "[]")[0] == 400
    assert interests.load(ask.settings).follow == []
    status, _, body = ask("PUT", "/api/interests", ok, choice)
    assert status == 200 and json.loads(body)["follow"] == ["Kestrel"] == interests.load(ask.settings).follow


def test_another_device_needs_the_key(ask, monkeypatch):
    ask.handler.keywords["key"] = "secret-key"
    assert ask("GET", "/")[0] == 200, "this machine doesn't"
    real = reader.Handler.__init__

    def far(self, request, address, server, **k):
        real(self, request, ("192.0.2.7", 1), server, **k)
    monkeypatch.setattr(reader.Handler, "__init__", far)
    assert ask("GET", "/data/index.json")[0] == 403 and ask("GET", "/?key=wrong")[0] == 403
    status, head, _ = ask("GET", "/?key=secret-key")
    assert status == 303 and "HttpOnly" in head["Set-Cookie"] and head["Location"] == "./"
    assert ask("GET", "/data/index.json", {"Cookie": head["Set-Cookie"].split(";")[0]})[0] == 200


# ---- what the reader follows and hides

def cluster(title, importance=5.0):
    now = datetime(2026, 11, 26, tzinfo=timezone.utc)
    item = Item("i", "s", "S", "ai", None, "editorial", 1, "en", title, "https://s.example/x", "", now, now)
    return Cluster(id=title, items=[item], importance=importance)


def test_a_name_brings_its_aliases_but_an_alias_only_itself():
    def hit(term, title):
        return interests.first_match(interests.patterns([term]), title)
    assert hit("谷歌", "Gemini gets a new voice") == "谷歌" and hit("Google", "谷歌发布新模型") == "Google"
    assert not hit("iPhone", "Apple opens a new campus") and not hit("Meta", "Metal prices fall")
    assert hit("港口", "Orrin 港口罢工进入第三天")


def test_following_lifts_and_hiding_removes():
    who = interests.Interests(follow=["Kestrel"], hide=["Orrin"])
    cs = [cluster("Kestrel ships a chip"), cluster("Orrin port strike"), cluster("Rain in the hills")]
    left = interests.without_hidden(who, cs)
    interests.mark_followed(who, left, interests.LIFT)
    assert [(c.followed, c.importance) for c in left] == [("Kestrel", 6.5), ("", 5.0)]


def test_a_reader_who_set_nothing_changes_nothing():
    who = interests.Interests()
    cs = [cluster("Kestrel ships a chip")]
    interests.mark_followed(who, cs, interests.LIFT)
    assert interests.without_hidden(who, cs) == cs and cs[0].importance == 5.0
    assert interests.rule(cs) == "" and interests.introduce(who) == interests.READER


def test_choices_in_the_app_win_over_settings_and_survive_damage(tmp_path):
    s = config.load()
    s.raw["paths"]["data_dir"] = str(tmp_path)
    s.raw["reader"] = {"about": "a  nurse\nin a small town", "follow": ["Orrin"], "hide": "not a list"}
    who = interests.load(s)
    assert (who.about, who.follow, who.hide) == ("a nurse in a small town", ["Orrin"], [])
    interests.save(s, ["Kestrel", 7, None, "x" * 500], ["Orrin"])
    who = interests.load(s)
    assert who.follow == ["Kestrel", "7", "x" * interests.MAX_LEN] and who.hide == ["Orrin"] and who.about.startswith("a nurse")
    (tmp_path / interests.FILE).write_text("{ broken")
    assert interests.load(s).follow == ["Orrin"]


def test_the_wheel_carries_the_app():
    names = {p.name for p in Path(reader.APP).iterdir()}
    assert {"index.html", "app.js", "app.css", "sw.js", "app.webmanifest", "icon.svg", "icon-180.png", "icon-512.png"} <= names
    listed = {n for n, _ in reader.app_files()}
    assert listed >= names - {".DS_Store"}
