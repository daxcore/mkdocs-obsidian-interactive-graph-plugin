# ECharts
## Graph JavaScript by Apache ECharts

The plugin ships [`interactive_graph.js`](https://raw.githubusercontent.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/main/obsidian_interactive_graph/assets/javascripts/interactive_graph.js){:target="\_blank"} and [`interactive_graph.css`](https://raw.githubusercontent.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/main/obsidian_interactive_graph/assets/stylesheets/interactive_graph.css){:target="\_blank"} and injects them automatically, so nothing has to be copied — see [[1-Setup|Setup]].

To customize the graph, download both files and place them in your documentation directory:

- `docs/YourSiteName/assets/javascripts/interactive_graph.js`
- `docs/YourSiteName/assets/stylesheets/interactive_graph.css`

A local copy is detected and used instead of the bundled one.

Beginning from version `0.3.0` the default graph inside the sidebar was minimized to edges related to the current page only. Set `global: true` in the plugin configuration to restore the previous behavior.

## Live Editor

There is a web-based live editor for the #EChart JavaScript file: [Live Editor](https://echarts.apache.org/examples/en/editor.html?c=graph){:target="\_blank"}
