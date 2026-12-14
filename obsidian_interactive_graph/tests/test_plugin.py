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


def make_config(tmp_path, **extra):
    docs = tmp_path / "docs"
    docs.mkdir(exist_ok=True)
    config = SimpleNamespace(
        site_name="Example page",
        docs_dir=str(docs),
        extra_javascript=[],
        extra_css=[],
    )
    for key, value in extra.items():
        setattr(config, key, value)
    return config


def test_on_config_injects_bundled_assets(tmp_path):
    plugin = ObsidianInteractiveGraphPlugin()
    config = make_config(tmp_path)

    plugin.on_config(config)

    assert plugin.inject_assets
    assert config.extra_javascript == [
        "https://fastly.jsdelivr.net/npm/jquery/dist/jquery.min.js",
        "https://fastly.jsdelivr.net/npm/echarts/dist/echarts.min.js",
        "assets/javascripts/interactive_graph_config.js",
        "assets/javascripts/interactive_graph.js",
    ]
    assert config.extra_css == ["assets/stylesheets/interactive_graph.css"]


def test_on_config_does_not_duplicate_existing_entries(tmp_path):
    plugin = ObsidianInteractiveGraphPlugin()
    config = make_config(tmp_path)
    config.extra_javascript = [
        "https://fastly.jsdelivr.net/npm/echarts/dist/echarts.min.js"
    ]
    config.extra_css = ["assets/stylesheets/interactive_graph.css"]

    plugin.on_config(config)

    assert config.extra_javascript.count(
        "https://fastly.jsdelivr.net/npm/echarts/dist/echarts.min.js"
    ) == 1
    assert config.extra_css == ["assets/stylesheets/interactive_graph.css"]


def test_on_config_keeps_local_assets(tmp_path):
    local_js = tmp_path / "docs" / "assets" / "javascripts" / "interactive_graph.js"
    local_js.parent.mkdir(parents=True)
    local_js.write_text("// local copy", encoding="utf-8")
    plugin = ObsidianInteractiveGraphPlugin()
    config = make_config(tmp_path)

    plugin.on_config(config)

    assert not plugin.inject_assets
    assert config.extra_javascript == []
    assert config.extra_css == []


def test_assets_can_be_disabled(tmp_path):
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.config = {"assets": False}
    config = make_config(tmp_path)

    plugin.on_config(config)

    assert not plugin.inject_assets
    assert config.extra_javascript == []
    assert config.extra_css == []


def test_global_option_is_written_to_config_script():
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.config = {"global": True}

    assert json.loads(plugin.config_script().split("=", 1)[1].strip().rstrip(";")) == {
        "global": True,
        "depth": 1,
    }


def test_depth_option_is_written_to_config_script():
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.config = {"depth": 2}

    assert json.loads(plugin.config_script().split("=", 1)[1].strip().rstrip(";")) == {
        "global": False,
        "depth": 2,
    }


def test_invalid_depth_falls_back_to_one():
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.config = {"depth": 0}

    assert json.loads(plugin.config_script().split("=", 1)[1].strip().rstrip(";")) == {
        "global": False,
        "depth": 1,
    }


def test_create_config_js(tmp_path):
    plugin = ObsidianInteractiveGraphPlugin()
    plugin.config = {"global": True}

    plugin.create_config_js({"site_dir": str(tmp_path)})

    config_file = tmp_path / "assets" / "javascripts" / "interactive_graph_config.js"
    text = config_file.read_text(encoding="utf-8")
    assert json.loads(text.split("=", 1)[1].strip().rstrip(";")) == {
        "global": True,
        "depth": 1,
    }


def test_create_graph_json_skips_hidden_pages(tmp_path):
    plugin = make_plugin()
    plugin.nodes = {
        "Example page/index": {
            "id": 0,
            "title": "Home",
            "url": "/",
            "symbolSize": 1,
            "markdown": "",
            "is_index": True,
            "in_graph": True,
        },
        "Example page/Hidden": {
            "id": 1,
            "title": "Hidden",
            "url": "/Hidden/",
            "symbolSize": 1,
            "markdown": "",
            "is_index": False,
            "in_graph": False,
        },
    }
    plugin.data["links"] = [
        {"source": "0", "target": "1"},
    ]

    plugin.create_graph_json({"site_dir": str(tmp_path)})

    graph_file = tmp_path / "assets" / "javascripts" / "graph.json"
    data = json.loads(graph_file.read_text(encoding="utf-8"))
    assert [node["name"] for node in data["nodes"]] == ["Home"]
    assert data["links"] == []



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
