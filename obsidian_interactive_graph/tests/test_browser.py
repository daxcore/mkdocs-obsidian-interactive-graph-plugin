import contextlib
import functools
import http.server
import os
import socket
import subprocess
import sys
import threading

import pytest

playwright_sync_api = pytest.importorskip(
    "playwright.sync_api", reason="playwright is not installed"
)


DOCS = {
    "index.md": "# Home\n\n[[B]]\n",
    "B.md": "# B\n\n[[C]]\n",
    "C.md": "# C\n\n[[D]]\n",
    "D.md": "# D\n",
}


@contextlib.contextmanager
def built_site(tmp_path, **plugin_options):
    docs = tmp_path / "docs"
    docs.mkdir()
    for name, content in DOCS.items():
        (docs / name).write_text(content, encoding="utf-8")

    # reserve a free port so site_url matches the URL the test serves the site at
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    options = "".join(f"      {key}: {value}\n" for key, value in plugin_options.items())
    config = tmp_path / "mkdocs.yml"
    config.write_text(
        "site_name: Smoke Site\n"
        f"site_url: http://127.0.0.1:{port}/\n"
        "theme:\n"
        "  name: material\n"
        "plugins:\n"
        "  - obsidian-interactive-graph:\n" + options,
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

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", port), functools.partial(QuietHandler, directory=str(site))
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield site, f"http://127.0.0.1:{port}/"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def launch_chromium(playwright):
    executable = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    if executable:
        return playwright.chromium.launch(executable_path=executable, headless=True)
    return playwright.chromium.launch(headless=True)


def graph_names(page):
    return page.evaluate(
        "() => myChart.getOption().series[0].data.map((node) => node.name).sort()"
    )


@pytest.mark.smoke
def test_graph_renders_and_filters_in_a_browser(tmp_path):
    with built_site(tmp_path, depth=2) as (site, url):
        assert (site / "assets" / "javascripts" / "graph.json").exists()

        with playwright_sync_api.sync_playwright() as playwright:
            try:
                browser = launch_chromium(playwright)
            except playwright_sync_api.Error as error:
                if "Executable doesn't exist" in str(error):
                    pytest.skip(
                        "chromium is not installed, run: playwright install chromium"
                    )
                raise
            try:
                page = browser.new_page(viewport={"width": 1400, "height": 900})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))

                page.goto(url, wait_until="networkidle")
                page.wait_for_selector("#graph canvas")
                page.wait_for_function(
                    "() => window.option && option.series[0].data.length > 0"
                )

                assert page.evaluate("window.INTERACTIVE_GRAPH") == {
                    "global": False,
                    "depth": 2,
                }
                # depth 2 from Home reaches B and C, but not D
                assert graph_names(page) == ["B", "C", "Home"]

                page.click("#graph_button")
                page.wait_for_selector("#graph_search")
                page.fill("#graph_search", "C")
                page.wait_for_function(
                    "() => myChart.getOption().series[0].data.length === 1"
                )
                assert graph_names(page) == ["C"]
                assert page.evaluate(
                    "() => myChart.getOption().series[0].links.length"
                ) == 0

                page.fill("#graph_search", "")
                page.wait_for_function(
                    "() => myChart.getOption().series[0].data.length === 4"
                )
                assert errors == []
            finally:
                browser.close()
