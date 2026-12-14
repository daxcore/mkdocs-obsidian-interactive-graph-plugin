from __future__ import annotations

import json
import os
import re

from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin, get_plugin_logger
from mkdocs.structure.files import File
from mkdocs.structure.files import Files as MkDocsFiles
from mkdocs.structure.pages import Page as MkDocsPage
from mkdocs.structure.nav import Navigation as MkDocsNav


# Assets shipped with the plugin, injected unless the docs provide their own
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
JS_ASSET = "assets/javascripts/interactive_graph.js"
JS_CONFIG_ASSET = "assets/javascripts/interactive_graph_config.js"
CSS_ASSET = "assets/stylesheets/interactive_graph.css"
DEFAULT_JQUERY_URL = "https://fastly.jsdelivr.net/npm/jquery/dist/jquery.min.js"
DEFAULT_ECHARTS_URL = "https://fastly.jsdelivr.net/npm/echarts/dist/echarts.min.js"


# Obsidian: [[Link#Anchor|Custom Text]]
# Markdown: [Custom Text](Link), [Custom Text](<Link With Spaces> "Title")
LINK_PATTERN = re.compile(
    r"(?<!\!)\[\[(?P<obsidianlink>[^\|^\]\#]+)(?:.*?)\]\]"
    r"|(?<!\!)\[[^\]]*\]\("
    r"\s*(?:<(?P<markdownlink_angle>[^>]+)>|(?P<markdownlink>[^)\s#]+))"
    r"(?:#[^)\s]*)?"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?"
    r"\s*\)"
)
EXTERNAL_LINK_PATTERN = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//|#)")


class ObsidianInteractiveGraphPlugin(BasePlugin):
    config_scheme = (
        (
            "assets",
            config_options.Type(bool, default=True),
        ),
        (
            "global",
            config_options.Type(bool, default=False),
        ),
        (
            "depth",
            config_options.Type(int, default=1),
        ),
        (
            "jquery_url",
            config_options.Type(str, default=DEFAULT_JQUERY_URL),
        ),
        (
            "echarts_url",
            config_options.Type(str, default=DEFAULT_ECHARTS_URL),
        ),
    )

    def __init__(self):
        super().__init__()
        self.logger = get_plugin_logger(__name__)
        self.nodes = {}
        self.site_path = ""
        self.use_directory_urls = True
        self.current_id = 0
        self.inject_assets = False
        self.data = json.loads('{ "nodes": [], "links": [] }')

    @property
    def id(self):
        current_id = self.current_id
        self.current_id += 1
        return current_id

    def get_path(self, base: str, *argv: str) -> str:
        from urllib.parse import urljoin
        result = base
        for path in argv:
            result = urljoin(result, path)
        return result

    def get_page_path(self, page: MkDocsPage) -> str:
        return self.get_path(self.site_path, page.file.src_uri).replace(".md", "")

    def page_if_exists(self, page: str) -> str | None:
        page = self.get_path(self.site_path, page)
        return page if page in self.nodes else None

    def collect_pages(self, nav: MkDocsNav, config: MkDocsConfig):
        for page in nav.pages:
            page.read_source(config=config)
            meta = getattr(page, "meta", None) or {}
            self.nodes[self.get_page_path(page)] = {
                "id": self.id,
                "title": page.title,
                "url": page.abs_url,
                "symbolSize": 0,
                "markdown": page.markdown,
                "is_index": page.is_index,
                "in_graph": meta.get("graph", True) is not False,
            }

    def resolve_link(self, page_path: str, link: str, as_directory: bool) -> str:
        # 1st: link to global page if exists
        target = self.page_if_exists(link)
        if target is not None:
            return target

        # 2nd: search relative to the current page. Markdown links follow MkDocs
        # URLs, where the current page is a directory (use_directory_urls).
        base = page_path + "/" if as_directory else page_path
        candidate = self.get_path(base, link)
        if candidate in self.nodes:
            return candidate
        target = self.page_if_exists(candidate)
        if target is not None:
            return target

        # 3rd: find something that matches: shortest path depth
        return find_best_target(self.nodes, link)

    def parse_markdown(self, markdown: str, page: MkDocsPage):
        # Obsidian: [[Link#Anchor|Custom Text]]
        # Markdown: [Custom Text](Link), [Custom Text](<Link With Spaces> "Title")
        for match in LINK_PATTERN.finditer(markdown):
            obsidian_link = match.group("obsidianlink")
            markdown_link = match.group("markdownlink") or match.group("markdownlink_angle")
            if markdown_link is not None:
                # Angle-bracket destinations may include an anchor.
                markdown_link = markdown_link.split("#", 1)[0]
            wikilink = obsidian_link or markdown_link
            if not wikilink:
                continue

            # Markdown links may point to external URLs or non-page assets,
            # which are not part of the page graph.
            if markdown_link is not None and EXTERNAL_LINK_PATTERN.match(markdown_link):
                continue

            # get the nodes key
            page_path = self.get_page_path(page)

            # search page path of target page
            target_page_path = ""

            # link to self if wikilink is index and current page is index
            if wikilink == "index" and self.nodes[page_path]["is_index"]:
                target_page_path = page_path
            else:
                target_page_path = self.resolve_link(
                    page_path,
                    wikilink,
                    as_directory=markdown_link is not None and self.use_directory_urls,
                )

            if target_page_path == "":
                # Only warn for unresolved Obsidian links; unresolved Markdown
                # links are commonly external links or assets.
                if obsidian_link is not None:
                    self.logger.warning(page.file.src_uri + ": no target page found for wikilink: " + wikilink)
                continue

            link = {
                "source": str(self.nodes[page_path]["id"]),
                "target": str(self.nodes[target_page_path]["id"])
            }
            self.data["links"].append(link)

            # rate +1 if page has link of is linked
            self.nodes[page_path]["symbolSize"] = self.nodes[page_path].get("symbolSize", 1) + 1
            self.nodes[target_page_path]["symbolSize"] = self.nodes[target_page_path].get("symbolSize", 1) + 1

    def create_graph_json(self, config: MkDocsConfig):
        hidden = {
            str(v["id"]) for v in self.nodes.values() if not v.get("in_graph", True)
        }
        for v in self.nodes.values():
            if not v.get("in_graph", True):
                continue
            node = {
                "id": str(v["id"]),
                "name": v["title"],
                "symbolSize": v["symbolSize"],
                "value": v["url"]
            }
            self.data["nodes"].append(node)

        self.data["links"] = [
            link
            for link in self.data["links"]
            if link["source"] not in hidden and link["target"] not in hidden
        ]

        filename = os.path.join(config['site_dir'], 'assets', 'javascripts', 'graph.json')
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w') as file:
            json.dump(self.data, file, sort_keys=False, indent=2)

    def create_config_js(self, config: MkDocsConfig):
        filename = os.path.join(config["site_dir"], *JS_CONFIG_ASSET.split("/"))
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "w", encoding="utf-8") as file:
            file.write(self.config_script())

    def on_config(self, config: MkDocsConfig, **kwargs):
        self.site_path = config.site_name + "/"
        self.use_directory_urls = getattr(config, "use_directory_urls", True)
        self.inject_assets = False
        if self.option("assets"):
            self.prepare_assets(config)
        return config

    def on_files(self, files: MkDocsFiles, config: MkDocsConfig, **kwargs) -> MkDocsFiles:
        if not self.inject_assets:
            return files

        files.append(
            File.generated(
                config,
                CSS_ASSET,
                abs_src_path=os.path.join(ASSETS_DIR, "stylesheets", "interactive_graph.css"),
            )
        )
        files.append(
            File.generated(
                config,
                JS_ASSET,
                abs_src_path=os.path.join(ASSETS_DIR, "javascripts", "interactive_graph.js"),
            )
        )
        return files

    def option(self, name: str):
        config = getattr(self, "config", None)
        if not config:
            return self.config_scheme_defaults().get(name)
        value = config.get(name)
        if value is None:
            return self.config_scheme_defaults().get(name)
        return value

    def config_scheme_defaults(self) -> dict:
        return {key: option.default for key, option in self.config_scheme}

    def config_script(self) -> str:
        depth = self.option("depth")
        if not isinstance(depth, int) or depth < 1:
            depth = 1
        settings = {
            "global": bool(self.option("global")),
            "depth": depth,
        }
        return "window.INTERACTIVE_GRAPH = " + json.dumps(settings) + ";\n"

    def prepare_assets(self, config: MkDocsConfig):
        docs_dir = getattr(config, "docs_dir", None)
        extra_js = getattr(config, "extra_javascript", None)
        extra_css = getattr(config, "extra_css", None)
        if not docs_dir or extra_js is None or extra_css is None:
            return

        # a local copy is a customization, leave it and its includes alone
        if os.path.exists(os.path.join(docs_dir, JS_ASSET)):
            self.logger.info(
                "found %s, using the local asset instead of the bundled one", JS_ASSET
            )
            return

        # libraries first, so scripts already configured in the docs can use them
        libraries = [
            url
            for url in (self.option("jquery_url"), self.option("echarts_url"))
            if url and url not in extra_js
        ]
        extra_js[0:0] = libraries
        for asset in (JS_CONFIG_ASSET, JS_ASSET):
            if asset not in extra_js:
                extra_js.append(asset)
        if CSS_ASSET not in extra_css:
            extra_css.append(CSS_ASSET)
        self.inject_assets = True

    def on_nav(self, nav: MkDocsNav, files: MkDocsFiles, config: MkDocsConfig, **kwargs):
        self.collect_pages(nav, config)

    def on_page_markdown(self, markdown: str, page: MkDocsPage, config: MkDocsConfig, files: MkDocsFiles, **kwargs):
        self.parse_markdown(markdown, page)

    def on_env(self, env, config: MkDocsConfig, files: MkDocsFiles):
        self.create_graph_json(config)
        if self.inject_assets:
            self.create_config_js(config)


def find_best_target(nodes, wikilink: str) -> str:
    abslen = None
    target_page_path = ""
    pattern = re.compile(r"(.*" + re.escape(wikilink) + r"[^/]*$)")
    for k in nodes.keys():
        if pattern.search(k):
            curlen = k.count('/')
            if abslen is None or curlen < abslen:
                target_page_path = k
                abslen = curlen
    return target_page_path
