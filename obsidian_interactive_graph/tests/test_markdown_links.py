import logging
from types import SimpleNamespace

from obsidian_interactive_graph.plugin import ObsidianInteractiveGraphPlugin


def make_page(src_uri: str = "index.md"):
    return SimpleNamespace(file=SimpleNamespace(src_uri=src_uri))


def make_plugin() -> ObsidianInteractiveGraphPlugin:
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.site_path = "Example page/"
    pages = [
        ("index", True),
        ("Other", False),
        ("Usage/Setup", False),
        ("Usage/ECharts", False),
    ]
    plugin.nodes = {
        f"Example page/{name}": {
            "id": index,
            "title": name,
            "url": f"/{name}/",
            "symbolSize": 0,
            "markdown": "",
            "is_index": is_index,
        }
        for index, (name, is_index) in enumerate(pages)
    }
    return plugin


def test_markdown_link_creates_link():
    plugin = make_plugin()
    plugin.parse_markdown("See [Other](Other) for details.", make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "1"}]
    assert plugin.nodes["Example page/index"]["symbolSize"] == 1
    assert plugin.nodes["Example page/Other"]["symbolSize"] == 1


def test_markdown_link_supports_anchor():
    plugin = make_plugin()
    plugin.parse_markdown("[Other](Other#Heading)", make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "1"}]


def test_markdown_link_supports_title():
    plugin = make_plugin()
    plugin.parse_markdown('[Other](Other "Title")', make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "1"}]


def test_markdown_link_supports_angle_brackets():
    plugin = make_plugin()
    plugin.parse_markdown("[Other](<Other>)", make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "1"}]


def test_markdown_link_supports_angle_brackets_with_anchor():
    plugin = make_plugin()
    plugin.parse_markdown("[Other](<Other#Heading>)", make_page())

    assert plugin.data["links"] == [{"source": "0", "target": "1"}]


def test_markdown_link_resolves_relative_to_page_url():
    plugin = make_plugin()
    plugin.parse_markdown("[ECharts](../ECharts)", make_page("Usage/Setup.md"))

    assert plugin.data["links"] == [{"source": "2", "target": "3"}]


def test_markdown_link_resolves_parent_directory():
    plugin = make_plugin()
    plugin.parse_markdown("[Other](../../Other)", make_page("Usage/Setup.md"))

    assert plugin.data["links"] == [{"source": "2", "target": "1"}]


def test_markdown_link_does_not_fall_back_to_parent_match():
    plugin = make_plugin()
    plugin.parse_markdown("[Other](../Other)", make_page("Usage/Setup.md"))

    assert plugin.data["links"] == []


def test_markdown_link_uses_file_semantics_without_directory_urls():
    plugin = make_plugin()
    plugin.use_directory_urls = False
    plugin.parse_markdown("[ECharts](ECharts)", make_page("Usage/Setup.md"))

    assert plugin.data["links"] == [{"source": "2", "target": "3"}]


def test_markdown_links_ignore_images_and_embeds():
    plugin = make_plugin()
    plugin.parse_markdown("![alt](Other) ![[Other]]", make_page())

    assert plugin.data["links"] == []


def test_markdown_links_ignore_external_urls_without_warning(caplog):
    plugin = make_plugin()

    with caplog.at_level(logging.WARNING):
        plugin.parse_markdown(
            "[Google](https://google.com) [Mail](mailto:test@example.com) [Top](#top)",
            make_page(),
        )

    assert plugin.data["links"] == []
    assert "no target page found" not in caplog.text


def test_markdown_links_ignore_assets_without_warning(caplog):
    plugin = make_plugin()

    with caplog.at_level(logging.WARNING):
        plugin.parse_markdown("[Graph](../assets/javascripts/graph.json)", make_page())

    assert plugin.data["links"] == []
    assert "no target page found" not in caplog.text


def test_markdown_and_obsidian_links_work_in_parallel():
    plugin = make_plugin()
    plugin.parse_markdown("[[Other]] and [ECharts](Usage/ECharts)", make_page())

    assert plugin.data["links"] == [
        {"source": "0", "target": "1"},
        {"source": "0", "target": "3"},
    ]
