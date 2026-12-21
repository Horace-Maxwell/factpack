"""Old news (pagedate.py, editorial.old_page): the article's own page has the last word on its age."""
import json
from datetime import UTC, date, datetime, timedelta

import pytest

from factpack import editorial
from factpack.fetch import Item
from factpack.pagedate import published_day, stamped_day
from factpack.process import Cluster

TODAY = date(2026, 11, 26)


def ld(**kw):
    return f'<script type="application/ld+json">{json.dumps(kw)}</script>'


@pytest.mark.parametrize("html,day", [
    (ld(**{"@type": "NewsArticle", "datePublished": "2026-04-13T09:00:00Z"}), date(2026, 4, 13)),
    (ld(**{"@graph": [{"@type": ["Article"], "datePublished": "2026-04-13"}]}), date(2026, 4, 13)),
    ('<meta property="article:published_time" content="2026-04-13T09:00:00+08:00">', date(2026, 4, 13)),
    # an old page that was revised this week is not old news
    (ld(**{"@type": "Article", "datePublished": "2026-10-01", "dateModified": "2026-11-25"}), date(2026, 11, 25)),
    # the fields disagree: the newest wins
    (ld(**{"@type": "Article", "datePublished": "2026-04-13"})
     + '<meta property="article:published_time" content="2026-11-25">', date(2026, 11, 25)),
    # only an article counts: not the video beside it, not a revision date alone, not the footer
    (ld(**{"@type": "VideoObject", "datePublished": "2025-01-01"}), None),
    ('<meta property="article:modified_time" content="2024-01-01">', None),
    ("<footer>© 2019-01-01 Orrin Media</footer>", None),
    ('<script type="application/ld+json">{broken</script>', None),
    ("", None)])
def test_published_day(html, day):
    assert published_day(html) == day


@pytest.mark.parametrize("html,day", [
    ("<p>2026-08-04 09:12 Orrin 日报</p>", date(2026, 8, 4)),
    ("<p>2026年8月4日 星期二 09:12</p>", date(2026, 8, 4)),
    ("<p>2026-08-04 09:12</p><li>2026-11-25 18:00</li>", date(2026, 11, 25)),   # the newest one on the page
    ("<p>2026-08-04 09:12</p><li>2026-12-31 18:00</li>", date(2026, 8, 4)),     # not one from the future
    ("<p>2026-08-04</p>", None),                                                # no clock: could be anything
    ("<p>2026-13-45 09:12</p>", None),
    ("<script>var t='2026-08-04 09:12'</script>", None)])
def test_stamped_day(html, day):
    assert stamped_day(html, TODAY) == day


def item(url, tier="editorial"):
    now = datetime(2026, 11, 26, 13, tzinfo=UTC)
    return Item(id=url, source_id="s", source_name="S", section="ai", subsection=None, tier=tier, priority=5, lang="en",
                title="Kestrel opens a new harbour office in Orrin today", url=url, summary="",
                published=now - timedelta(hours=1), fetched=now)


@pytest.mark.parametrize("page,searched,tier,old", [
    (["t", "", "2026-04-13", ""], False, "editorial", "2026-04-13"),
    (["t", "", "2026-11-19", ""], False, "editorial", ""),            # seven days is not old
    (["t", "", "2026-11-18", ""], False, "editorial", "2026-11-18"),
    (["t", "", "", "2026-08-04"], True, "editorial", "2026-08-04"),   # a printed date counts for a news-search result
    (["t", "", "", "2026-08-04"], False, "editorial", ""),            # and only for one
    (["t", "", "2026-11-25", "2026-08-04"], True, "editorial", ""),   # the page's own field comes first
    (["t", "", "2023-01-01", ""], False, "community", ""),            # a forum may point at an old page
    (["t", ""], True, "editorial", "")])                              # a text cache from before 0.7
def test_old_page(page, searched, tier, old):
    assert editorial.old_page(item("https://a.example/1", tier), page, searched, TODAY, 7) == old


def test_enrich_takes_old_articles_off_a_story(monkeypatch):
    pages = {"https://a.example/1": ["old text", "", "2026-04-13", ""], "https://b.example/1": ["fresh text", "", "2026-11-26", ""],
             "https://c.example/1": ["old text", "", "2026-04-13", ""], "https://d.example/1": ["undated", "", "", ""]}
    monkeypatch.setattr(editorial, "read_page", lambda url, *a: pages[url])
    s = {"fetch": {"user_agent": "UA"}}

    def stories():
        return [Cluster(id="c1", items=[item("https://a.example/1"), item("https://b.example/1")]),
                Cluster(id="c2", items=[item("https://c.example/1")]), Cluster(id="c3", items=[item("https://d.example/1")])]

    old: dict = {}
    cs = stories()
    texts = editorial.enrich(s, cs, today=TODAY, old=old)
    assert old == {"c2": "2026-04-13"} and texts == {"c1": "fresh text", "c3": "undated"}
    assert [i.url for i in cs[0].items] == ["https://b.example/1"]  # and the card no longer cites the old article
    assert editorial.enrich(s, stories())["c2"] == "old text"  # without a day to compare with, nothing is judged
