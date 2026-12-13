from types import SimpleNamespace

from obsidian_interactive_graph.plugin import ObsidianInteractiveGraphPlugin


def make_page(src_uri: str = "index.md"):
    return SimpleNamespace(file=SimpleNamespace(src_uri=src_uri))


def make_plugin() -> ObsidianInteractiveGraphPlugin:
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.site_path = "Example page/"
    plugin.nodes = {
        "Example page/index": {
            "id": 0,
            "title": "Home",
            "url": "/",
            "symbolSize": 0,
            "markdown": "",
            "is_index": True,
        },
        "Example page/Other": {
            "id": 1,
            "title": "Other",
            "url": "/Other/",
            "symbolSize": 0,
            "markdown": "",
            "is_index": False,
        },
    }
    return plugin


def test_parse_markdown_creates_link():
    plugin = make_plugin()
    plugin.parse_markdown("See [[Other]] for details.", make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "1"}]
    assert plugin.nodes["Example page/index"]["symbolSize"] == 1
    assert plugin.nodes["Example page/Other"]["symbolSize"] == 1


def test_parse_markdown_supports_anchor_and_alias():
    plugin = make_plugin()
    plugin.parse_markdown("[[Other#Heading|Custom text]]", make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "1"}]


def test_parse_markdown_ignores_embeds():
    plugin = make_plugin()
    plugin.parse_markdown("![[Other]]", make_page())

    assert plugin.data["links"] == []


def test_parse_markdown_ignores_unknown_targets():
    plugin = make_plugin()
    plugin.parse_markdown("[[Missing]]", make_page())

    assert plugin.data["links"] == []
    assert plugin.nodes["Example page/index"]["symbolSize"] == 0


def test_parse_markdown_links_index_to_itself():
    plugin = make_plugin()
    plugin.parse_markdown("[[index]]", make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "0"}]


def test_parse_markdown_adds_one_link_per_occurrence():
    plugin = make_plugin()
    plugin.parse_markdown("[[Other]] [[Other#Heading|Alias]]", make_page())

    assert plugin.data["links"] == [
        {"source": "0", "target": "1"},
        {"source": "0", "target": "1"},
    ]
    assert plugin.nodes["Example page/Other"]["symbolSize"] == 2
