# Setup
## Setup in MkDocs

Activate the plugin in `mkdocs.yml`, but **note** that this plugin has to be located **before** plugins, that replace wikilinks by markdown links.

Both Obsidian wikilinks (`[[Link#Anchor|Custom Text]]`) and standard Markdown links (`[Custom Text](Link)`) are supported and can be mixed. Relative Markdown links follow MkDocs URLs, e.g. `[ECharts](../ECharts)` from `Usage/Setup.md`. The `.md` extension is not supported. External URLs and non-page assets are ignored.

```
plugins:
  - obsidian-interactive-graph

extra_javascript:
  - https://fastly.jsdelivr.net/npm/jquery/dist/jquery.min.js
  - https://fastly.jsdelivr.net/npm/echarts/dist/echarts.min.js
  - assets/javascripts/interactive_graph.js

extra_css:
  - assets/stylesheets/interactive_graph.css
```
