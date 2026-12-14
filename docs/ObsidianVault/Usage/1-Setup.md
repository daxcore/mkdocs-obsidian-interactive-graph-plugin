# Setup

This page belongs to [[3-Installation|Variant 3]], the manual integration into an existing MkDocs project.

## Setup in MkDocs

Activate the plugin in `mkdocs.yml`, but **note** that this plugin has to be located **before** plugins that replace wikilinks by markdown links.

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

Set `assets: false` if you include the CSS/JS yourself. A local `assets/javascripts/interactive_graph.js` in your documentation directory is detected and used instead of the bundled copy; see [[2-ECharts|ECharts]] for customizing the graph.

To keep a page out of the graph, add `graph: false` to its front matter:

```yaml
---
graph: false
---
```

The modal graph has a search field to filter pages by title.
