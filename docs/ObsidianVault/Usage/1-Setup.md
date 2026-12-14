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

extra_javascript:
  - https://fastly.jsdelivr.net/npm/jquery/dist/jquery.min.js
  - https://fastly.jsdelivr.net/npm/echarts/dist/echarts.min.js
  - assets/javascripts/interactive_graph.js

extra_css:
  - assets/stylesheets/interactive_graph.css
```

The required JavaScript and CSS files are described in [[2-ECharts|ECharts]].
