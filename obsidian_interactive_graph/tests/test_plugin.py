import json
from types import SimpleNamespace

from obsidian_interactive_graph.plugin import ObsidianInteractiveGraphPlugin


def make_page(src_uri: str):
    return SimpleNamespace(file=SimpleNamespace(src_uri=src_uri))


def make_plugin(site_path: str = "Example page/") -> ObsidianInteractiveGraphPlugin:
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.site_path = site_path
    return plugin


def test_get_path_joins_relative_path():
    plugin = make_plugin()
    assert plugin.get_path("Example page/", "docs/Test") == "Example page/docs/Test"
    assert plugin.get_path("Example page/", "Test.md") == "Example page/Test.md"


def test_get_page_path_strips_markdown_extension():
    plugin = make_plugin()
    assert plugin.get_page_path(make_page("docs/Test.md")) == "Example page/docs/Test"


def test_page_if_exists():
    plugin = make_plugin()
    plugin.nodes = {"Example page/docs/Test": {}}
    assert plugin.page_if_exists("docs/Test") == "Example page/docs/Test"
    assert plugin.page_if_exists("docs/Missing") is None


def test_on_config_sets_site_path():
    plugin = make_plugin(site_path="")
    plugin.on_config(SimpleNamespace(site_name="Example page"))
    assert plugin.site_path == "Example page/"


def test_id_increments():
    plugin = make_plugin()
    assert plugin.id == 0
    assert plugin.id == 1


def test_create_graph_json(tmp_path):
    plugin = make_plugin()
    plugin.nodes = {
        "Example page/index": {
            "id": 0,
            "title": "Home",
            "url": "/",
            "symbolSize": 2,
            "markdown": "",
            "is_index": True,
        },
        "Example page/Other": {
            "id": 1,
            "title": "Other",
            "url": "/Other/",
            "symbolSize": 1,
            "markdown": "",
            "is_index": False,
        },
    }

    plugin.create_graph_json({"site_dir": str(tmp_path)})

    graph_file = tmp_path / "assets" / "javascripts" / "graph.json"
    data = json.loads(graph_file.read_text(encoding="utf-8"))
    assert data["nodes"] == [
        {"id": "0", "name": "Home", "symbolSize": 2, "value": "/"},
        {"id": "1", "name": "Other", "symbolSize": 1, "value": "/Other/"},
    ]
    assert data["links"] == []
