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
