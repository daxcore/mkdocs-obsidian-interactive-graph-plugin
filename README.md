# Interactive Graph for Material for MkDocs
Plugin for Material for MkDocs to draw an interactive graph like Obsidian.
The graph inside the sidebar is only available on non-mobile websites. The modal view via the button next to the light/dark mode switch works on all devices.

Refer to [GitHub Pages](https://daxcore.github.io/mkdocs-obsidian-interactive-graph-plugin/) for a **demonstration** of the interactive graph in Material for MkDocs.

![Interactive graph demo: hover highlights neighbours, clicking a node navigates, the modal shows the whole vault](https://raw.githubusercontent.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/main/assets/graph-demo.gif)

[![Build Status](https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/actions/workflows/ci.yml)
[![PyPI Version](https://img.shields.io/pypi/v/mkdocs-obsidian-interactive-graph-plugin)](https://pypi.org/project/mkdocs-obsidian-interactive-graph-plugin/)
[![PyPi Downloads](https://img.shields.io/pypi/dm/mkdocs-obsidian-interactive-graph-plugin.svg)](https://pypi.org/project/mkdocs-obsidian-interactive-graph-plugin/)
[![GitHub License](https://img.shields.io/github/license/daxcore/mkdocs-obsidian-interactive-graph-plugin)](https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/blob/main/LICENSE)

# Three ways to use this plugin
There are three ways to get an interactive graph into your documentation:

| Variant | Best for | Approach |
| --- | --- | --- |
| [1: Fork and deploy with GitHub Pages](#variant-1-fork-and-deploy-with-github-pages) | Public documentation without local tooling | Fork this repository, add your pages and let the included workflow deploy them. |
| [2: Fork and run with Docker Compose](#variant-2-fork-and-run-with-docker-compose) | Self-hosted documentation and local previews | Fork or clone this repository and run the prebuilt Docker image with your own `mkdocs.yml` and `docs/`. |
| [3: Integrate into an existing MkDocs project](#variant-3-integrate-into-an-existing-mkdocs-project) | You already have a MkDocs site | Install the plugin from PyPI and add the configuration and assets to your project. |

# Variant 1: Fork and deploy with GitHub Pages
The easiest way to get your own documentation online is to fork this repository and use the included GitHub Actions workflow to deploy it to GitHub Pages. The site URL, repository URL and "edit" links are derived automatically from your fork and its default branch, so no changes to `mkdocs.yml` are required:

1. Fork the repository.
2. Add your Markdown files (e.g. an Obsidian vault) to `docs/ObsidianVault/`.
3. Enable GitHub Pages for the repository (only once):
   - **Settings → Pages → Source: GitHub Actions**, or
   - add a `PAGES_TOKEN` secret containing a personal access token with Pages write permission, so the workflow enables Pages automatically.

   GitHub does not allow the automatic `GITHUB_TOKEN` to create a Pages site, so this one-time step (or the token) cannot be avoided.
4. Push your changes to the default branch. The workflow in `.github/workflows/ci.yml` runs the tests, builds the plugin, builds the documentation with `mkdocs build` and deploys it with `actions/deploy-pages`.

After the first successful run your documentation is available at `https://<your-username>.github.io/<your-repo>/`.

**Note:** If Pages was previously configured to deploy from the `gh-pages` branch, switch the source to **GitHub Actions** once. The old `gh-pages` branch is no longer used.

**PyPI:** The release job only runs in the upstream repository `daxcore/mkdocs-obsidian-interactive-graph-plugin` and only for tags. In a fork it is skipped, so pushing branches or tags will never publish anything to PyPI.

# Variant 2: Fork and run with Docker Compose
Prebuilt images are published to the [GitHub Container Registry](https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/pkgs/container/mkdocs-obsidian-interactive-graph-plugin) on every release, so the image does not have to be built locally.

## Quick start
The image contains this documentation. To try it out without any local files:

```sh
docker run --rm -p 8000:8000 ghcr.io/daxcore/mkdocs-obsidian-interactive-graph-plugin:latest
```

The documentation is then served at http://localhost:8000. Images are tagged `latest`, `<major>.<minor>` and the full version, e.g. `0.4.0`.

## Use your own documentation
Fork or clone this repository, then:

1. Put your Markdown files (e.g. an Obsidian vault) into `docs/ObsidianVault/`.
2. Adapt `mkdocs.yml` to your site.
3. Adapt `.env` if you want to change the address or port (`IP` and `PORT`, default `0.0.0.0:8000`).

Then pull the image and start the container:

```sh
docker compose pull
docker compose up -d
```

`compose.yml` mounts `mkdocs.yml` and `docs/` from the checkout read-only into the published image, so the container always serves the local pages and configuration. Stop it with `docker compose down`.

## Development
To build the image from the local sources instead of using the published one:

```sh
docker compose -f compose.yml -f compose.dev.yml up --build
```

`compose.dev.yml` sets `DEV=ON`, which installs the plugin from the local checkout instead of PyPI. Without `DEV=ON` the image installs the released plugin from PyPI.

### Tests
```sh
pip install -e ".[test]"
pytest
```

The browser smoke test renders a built site and checks the graph and its search in real Chromium:

```sh
pip install -e ".[smoke]"
python -m playwright install chromium
pytest -m smoke
```

# Variant 3: Integrate into an existing MkDocs project
Use this variant if you already have a MkDocs project and only want to add the plugin.

## Installation
Available on [PyPI](https://pypi.org/project/mkdocs-obsidian-interactive-graph-plugin/).
Install via `pip install mkdocs-obsidian-interactive-graph-plugin` or add it to your `requirements.txt`.

## Usage
### Setup in MkDocs
Activate the plugin in `mkdocs.yml`, but **note** that this plugin has to be located before plugins that replace wikilinks by markdown links.

The graph is built from both Obsidian-style wikilinks and standard Markdown links, which can be mixed freely:

- Obsidian: `[[Link#Anchor|Custom Text]]`
- Markdown: `[Custom Text](Link)` or `[Custom Text](Link#Anchor)`
- Relative Markdown: `[Custom Text](../Link)`

Relative Markdown links are resolved like MkDocs URLs (`use_directory_urls: true`, the default). For example, `[ECharts](../2-ECharts)` in `Usage/1-Setup.md` links to `Usage/2-ECharts.md`. The `.md` extension is not supported. External URLs and non-page assets are ignored.

```yaml
plugins:
  - obsidian-interactive-graph
```

That is all: the plugin injects its own JavaScript, stylesheet and the jQuery/ECharts dependencies. All settings are optional:

```yaml
plugins:
  - obsidian-interactive-graph:
      assets: true       # inject the bundled CSS/JS and libraries
      global: false      # sidebar shows only the current page's neighbourhood
      depth: 1           # how many links to follow from the current page
      jquery_url: https://fastly.jsdelivr.net/npm/jquery/dist/jquery.min.js
      echarts_url: https://fastly.jsdelivr.net/npm/echarts/dist/echarts.min.js
```

Set `assets: false` if you include the CSS/JS yourself. If a local `docs/.../assets/javascripts/interactive_graph.js` exists, the plugin uses it instead of the bundled one.

To keep a page out of the graph, add `graph: false` to its front matter:

```yaml
---
graph: false
---
```

The modal graph has a search field to filter pages by title.

### Graph JavaScript by Apache ECharts
The bundled [`interactive_graph.js`](https://raw.githubusercontent.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/main/obsidian_interactive_graph/assets/javascripts/interactive_graph.js) and [`interactive_graph.css`](https://raw.githubusercontent.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/main/obsidian_interactive_graph/assets/stylesheets/interactive_graph.css) can be copied into your documentation directory to customize them:

- `docs/YourSiteName/assets/javascripts/interactive_graph.js`
- `docs/YourSiteName/assets/stylesheets/interactive_graph.css`

Beginning from version `0.3.0` the default graph inside the sidebar was minimized to edges related to the current page only. Set `global: true` in the plugin configuration to restore the previous behavior.

# Limitations
There is a bug in ECharts library in pinch to zoom feature (https://github.com/apache/echarts/pull/21068), but it seems like they will not fix it. Anybody can fix it by its own, by downloading the current version of the javascript library and patching via diff of the pull-request and use this in the mkdocs configuration. May another good idea could be, to not use the ECharts library... There is another project like this, that uses D3 library instead of ECharts: https://github.com/develmusa/mkdocs-network-graph-plugin including some more improvements.

# References
* https://www.mkdocs.org/
* https://squidfunk.github.io/mkdocs-material/
* https://github.com/ndy2/mkdocs-obsidian-support-plugin/tree/main
* https://github.com/GooRoo/mkdocs-obsidian-bridge
* https://github.com/blueswen/mkdocs-glightbox
* https://echarts.apache.org
* https://github.com/mkdocs/catalog
