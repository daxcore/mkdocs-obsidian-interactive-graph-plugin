import json
import subprocess
import sys


def test_mkdocs_build_creates_graph(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "index.md").write_text("# Home\n\n[[Other]]\n", encoding="utf-8")
    (docs / "Other.md").write_text("# Other\n\nBack to [Home](index).\n", encoding="utf-8")
    usage = docs / "Usage"
    usage.mkdir()
    (usage / "Setup.md").write_text("# Setup\n\n[ECharts](../ECharts)\n", encoding="utf-8")
    (usage / "ECharts.md").write_text("# ECharts\n", encoding="utf-8")

    config = tmp_path / "mkdocs.yml"
    config.write_text(
        "site_name: Test Site\n"
        "docs_dir: docs\n"
        "plugins:\n"
        "  - obsidian-interactive-graph\n",
        encoding="utf-8",
    )
    site = tmp_path / "site"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "mkdocs",
            "build",
            "-f",
            str(config),
            "-d",
            str(site),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr

    graph_file = site / "assets" / "javascripts" / "graph.json"
    graph = json.loads(graph_file.read_text(encoding="utf-8"))
    assert {node["name"] for node in graph["nodes"]} == {"Home", "Other", "Setup", "ECharts"}
    assert len(graph["links"]) == 3

    # the bundled assets are injected and copied to the site
    assert (site / "assets" / "javascripts" / "interactive_graph.js").exists()
    assert (site / "assets" / "javascripts" / "interactive_graph_config.js").exists()
    assert (site / "assets" / "stylesheets" / "interactive_graph.css").exists()
    index = (site / "index.html").read_text(encoding="utf-8")
    assert "assets/javascripts/interactive_graph.js" in index
    assert "assets/stylesheets/interactive_graph.css" in index


def test_assets_can_be_disabled(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "index.md").write_text("# Home\n", encoding="utf-8")

    config = tmp_path / "mkdocs.yml"
    config.write_text(
        "site_name: Test Site\n"
        "docs_dir: docs\n"
        "plugins:\n"
        "  - obsidian-interactive-graph:\n"
        "      assets: false\n",
        encoding="utf-8",
    )
    site = tmp_path / "site"

    result = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "-f", str(config), "-d", str(site)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr

    assert not (site / "assets" / "javascripts" / "interactive_graph.js").exists()
    index = (site / "index.html").read_text(encoding="utf-8")
    assert "interactive_graph.js" not in index


def test_page_with_graph_false_is_hidden(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "index.md").write_text(
        "# Home\n\n[[Visible]] and [[Hidden]]\n", encoding="utf-8"
    )
    (docs / "Visible.md").write_text("# Visible\n", encoding="utf-8")
    (docs / "Hidden.md").write_text(
        "---\ngraph: false\n---\n\n# Hidden\n", encoding="utf-8"
    )

    config = tmp_path / "mkdocs.yml"
    config.write_text(
        "site_name: Test Site\n"
        "docs_dir: docs\n"
        "plugins:\n"
        "  - obsidian-interactive-graph\n",
        encoding="utf-8",
    )
    site = tmp_path / "site"

    result = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "-f", str(config), "-d", str(site)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr

    graph = json.loads(
        (site / "assets" / "javascripts" / "graph.json").read_text(encoding="utf-8")
    )
    assert {node["name"] for node in graph["nodes"]} == {"Home", "Visible"}
    ids = {node["id"] for node in graph["nodes"]}
    assert all(
        link["source"] in ids and link["target"] in ids for link in graph["links"]
    )

