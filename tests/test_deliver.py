"""IM bot delivery (Feishu, WeCom, DingTalk), FACTPACK_DELIVERY opt-in, message splitting, env setting overrides."""
import base64
import hashlib
import hmac
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from factpack import config, deliver
from factpack.demo import ScriptedLLM, build_pool, load_fixture
from factpack.pipeline import edit


class _Reply:
    def __init__(self, body, status=200):
        self.status_code, self._body, self.text = status, body, str(body)

    def json(self):
        return self._body


@pytest.fixture
def posts(monkeypatch):
    calls = []
    monkeypatch.setattr(deliver.httpx, "post", lambda url, **kw: calls.append((url, kw)) or _Reply({"code": 0}))
    return calls


def _settings(lang="zh"):
    s = config.load()
    s.raw.setdefault("output", {})["language"] = lang
    return s


def _demo_digest(lang="zh"):
    fx = load_fixture(lang)
    s = _settings(lang)
    pool, cache = build_pool(fx)
    with tempfile.TemporaryDirectory() as tmp:
        d = edit(s, pool, ScriptedLLM(fx), Path(tmp), lambda n: None, {}, cache, generated_at=datetime.fromisoformat(fx["now"]))
    return s, d


# ---------------------------------------------------------------- which targets are on


def test_delivery_env_switches_channels_on(monkeypatch):
    monkeypatch.setenv("FACTPACK_DELIVERY", "feishu, wecom,dingtalk,telegram")
    monkeypatch.setenv("FACTPACK_FEISHU_WEBHOOK_URL", "https://open.feishu.cn/open-apis/bot/v2/hook/abc")
    monkeypatch.setenv("FACTPACK_FEISHU_SECRET", "s3")
    monkeypatch.setenv("FACTPACK_WECOM_WEBHOOK_URL", "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=k")
    monkeypatch.setenv("FACTPACK_DINGTALK_WEBHOOK_URL", "https://oapi.dingtalk.com/robot/send?access_token=t")
    monkeypatch.setenv("FACTPACK_TELEGRAM_BOT_TOKEN", "123:abc")
    monkeypatch.setenv("FACTPACK_TELEGRAM_CHAT_ID", "42")
    tg = deliver.targets(_settings())
    assert set(tg) == {"feishu", "wecom", "dingtalk", "telegram"}
    assert tg["feishu"]["secret"] == "s3" and "secret" not in tg["wecom"]


def test_credential_alone_does_not_send(monkeypatch):
    monkeypatch.setenv("FACTPACK_FEISHU_WEBHOOK_URL", "https://open.feishu.cn/open-apis/bot/v2/hook/abc")
    assert deliver.targets(_settings()) == {}  # not listed in FACTPACK_DELIVERY, not enabled in settings


def test_explicit_disable_wins_over_env(monkeypatch):
    monkeypatch.setenv("FACTPACK_DELIVERY", "wecom")
    monkeypatch.setenv("FACTPACK_WECOM_WEBHOOK_URL", "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=k")
    s = _settings()
    s.raw["delivery"]["wecom"] = {"enabled": False}
    assert deliver.targets(s) == {}


def test_webhook_must_be_https(monkeypatch):
    monkeypatch.setenv("FACTPACK_DELIVERY", "dingtalk")
    monkeypatch.setenv("FACTPACK_DINGTALK_WEBHOOK_URL", "http://oapi.dingtalk.com/robot/send?access_token=t")
    with pytest.raises(config.ConfigError):
        deliver.targets(_settings())


# ---------------------------------------------------------------- senders


def test_feishu_card_and_signature(posts, monkeypatch):
    monkeypatch.setattr(deliver.time, "time", lambda: 1700000000)
    text = "## 📰 早报\n**标题** [Northwind](<https://northwind.example/a>) `AI·开源`\n-# FactPack · 12/12 源"
    assert deliver._feishu({"url": "https://open.feishu.cn/x", "secret": "sec"}, text, None, False) is None
    body = posts[0][1]["json"]
    md = body["card"]["elements"][0]["content"]
    assert md.startswith("**📰 早报**") and "](https://northwind.example/a)" in md and "`" not in md and "-# " not in md
    want = base64.b64encode(hmac.new(b"1700000000\nsec", digestmod=hashlib.sha256).digest()).decode()
    assert body["timestamp"] == "1700000000" and body["sign"] == want


def test_dingtalk_sign_in_url(posts, monkeypatch):
    monkeypatch.setattr(deliver.time, "time", lambda: 1700000000.123)
    err = deliver._dingtalk({"url": "https://oapi.dingtalk.com/robot/send?access_token=t", "secret": "sec"},
                            "## 📰 Morning brief\nline one\nline two", None, False)
    assert err is None
    url, kw = posts[0]
    q = parse_qs(urlsplit(url).query)
    want = base64.b64encode(hmac.new(b"sec", b"1700000000123\nsec", hashlib.sha256).digest()).decode()
    assert q["timestamp"] == ["1700000000123"] and q["sign"] == [want]
    assert kw["json"]["markdown"]["title"] == "📰 Morning brief"
    assert "line one  \nline two" in kw["json"]["markdown"]["text"]  # explicit line breaks


def test_bot_errors_in_body_are_failures(monkeypatch):
    monkeypatch.setattr(deliver.httpx, "post", lambda url, **kw: _Reply({"errcode": 310000, "errmsg": "sign not match"}))
    err = deliver._wecom({"url": "https://qyapi.weixin.qq.com/x"}, "hi", None, False)
    assert err and "310000" in err


# ---------------------------------------------------------------- message shaping


def test_split_bytes_keeps_everything_under_the_limit():
    text = "\n".join(["短行"] * 50 + ["长" * 3000] + ["end"])
    parts = deliver.split_bytes(text, 400)
    assert all(len(p.encode()) <= 400 for p in parts)
    assert "".join(parts).replace("\n", "") == text.replace("\n", "")


def test_im_messages_fit_and_drop_attachment_note():
    s, d = _demo_digest("zh")
    msgs = deliver.messages_for("wecom", s, d)
    assert msgs and all(len(m.encode()) <= deliver.BYTE_LIMITS["wecom"] for m in msgs)
    joined = "\n".join(msgs)
    assert "完整版见下方附件" not in joined and "Northwind" in joined
    assert "完整版见下方附件" in "\n".join(deliver.messages_for("discord_webhook", s, d))  # Discord still attaches


def test_im_targets_get_no_attachment(tmp_path, monkeypatch):
    sent = []
    monkeypatch.setitem(deliver.SENDERS, "feishu", lambda tgt, text, media, dry: sent.append((text, media)) or None)
    monkeypatch.setattr(deliver.time, "sleep", lambda s: None)
    s = _settings()
    md = tmp_path / "2026-11-26-早报.md"
    md.write_text("# 早报")
    res = deliver.send_messages(s, "2026-11-26", ["m0", "m1"], md, tag="t", target={"kind": "feishu"})
    assert res["ok"] and [x[0] for x in sent] == ["m0", "m1"] and all(m is None for _, m in sent)


def test_send_test_reports_each_target(monkeypatch, posts):
    monkeypatch.setenv("FACTPACK_DELIVERY", "feishu")
    monkeypatch.setenv("FACTPACK_FEISHU_WEBHOOK_URL", "https://open.feishu.cn/open-apis/bot/v2/hook/abc")
    res = deliver.send_test(_settings("en"))
    assert res == {"ok": True, "targets": {"feishu": {"ok": True}}}
    assert "test message" in posts[0][1]["json"]["card"]["elements"][0]["content"]


# ---------------------------------------------------------------- settings from the environment


def test_env_overrides_language_and_timezone(monkeypatch):
    monkeypatch.setenv("FACTPACK_LANGUAGE", "EN")
    monkeypatch.setenv("FACTPACK_TIMEZONE", "Asia/Shanghai")
    monkeypatch.setenv("FACTPACK_RSSHUB_URL", "http://localhost:1200")
    s = config.load()
    assert s.raw["output"]["language"] == "en" and s.raw["timezone"] == "Asia/Shanghai"
    assert any(src.enabled and src.url.startswith("http://localhost:1200") for src in s.sources)


@pytest.mark.parametrize("var,value", [("FACTPACK_LANGUAGE", "fr"), ("FACTPACK_TIMEZONE", "Mars/Olympus")])
def test_bad_env_settings_are_config_errors(monkeypatch, var, value):
    monkeypatch.setenv(var, value)
    with pytest.raises(config.ConfigError):
        config.load()


def test_unknown_delivery_names_warn_once(monkeypatch, caplog):
    monkeypatch.setenv("FACTPACK_DELIVERY", "feisu")
    monkeypatch.setenv("FACTPACK_FEISHU_WEBHOOK_URL", "https://open.feishu.cn/open-apis/bot/v2/hook/abc")
    with caplog.at_level("WARNING"):
        assert deliver.targets(_settings()) == {}
    assert sum("feisu" in r.message for r in caplog.records) == 1


def test_dingtalk_title_drops_link_targets():
    calls = []
    deliver.httpx.post, orig = (lambda url, **kw: calls.append(kw) or _Reply({"errcode": 0})), deliver.httpx.post
    try:
        deliver._dingtalk({"url": "https://oapi.dingtalk.com/robot/send?access_token=t"},
                          "- **Headline** [Src](<https://a.example/x>)\nmore", None, False)
    finally:
        deliver.httpx.post = orig
    assert calls[0]["json"]["markdown"]["title"] == "- Headline Src"
