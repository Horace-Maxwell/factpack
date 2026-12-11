"""Which sources a card may cite: merges across subjects are refused; links into an organization's own site count
as that organization's publication, whoever surfaced them."""
from types import SimpleNamespace as NS

from factpack import config
from factpack.editorial import compatible
from factpack.render import official_name, official_places


def cluster(title_zh, title="", entity="", url="https://a.example/x"):
    return NS(title_zh=title_zh, entity=entity, lead=NS(title=title, url=url))


def test_merges_across_different_subjects_are_refused():
    tanker = cluster("伊朗称两艘油轮触雷起火", entity="Iran")
    lab = cluster("", "Explosion at Russian research facility kills five", entity="Russia", url="https://b.example/y")
    assert not compatible(tanker, lab)
    # same subject in another language, or English headlines that share the story: allowed
    assert compatible(cluster("英伟达承诺改革芯片销售", entity="英伟达"),
                      cluster("", "Nvidia pledges chip sales overhaul", entity="NVIDIA", url="https://b.example/y"))
    assert compatible(cluster("", "Kestrel raises $320 million for cooling hardware", url="https://a.example/1"),
                      cluster("", "Cooling startup Kestrel raises $320 million", url="https://b.example/2"))
    # unknown subjects never block a merge
    assert compatible(cluster("Kestrel 完成融资"), cluster("Orrin 获投资", url="https://b.example/y"))


def test_links_into_an_official_site_are_named_and_labelled_by_it():
    places = official_places(config.load())
    assert official_name("https://openai.com/index/some-post", places) == "OpenAI News"
    assert official_name("https://github.com/someone/some-repo", places) is None
    assert official_name("https://huggingface.co/blog/someone/post", places) is None
