# ECharts
## Graph JavaScript by Apache ECharts

Download [`interactive_graph.js`](https://raw.githubusercontent.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/main/docs/ObsidianVault/assets/javascripts/interactive_graph.js){:target="\_blank"} and [`interactive_graph.css`](https://raw.githubusercontent.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/main/docs/ObsidianVault/assets/stylesheets/interactive_graph.css){:target="\_blank"}, then place them in your documentation directory:

- `docs/YourSiteName/assets/javascripts/interactive_graph.js`
- `docs/YourSiteName/assets/stylesheets/interactive_graph.css`

Beginning from version `0.3.0` the default graph inside the sidebar was minimized to edges related to the current page only. The previous behavior can be restored by setting `global` to `true` at line `draw_graph_sidebar(myChart, global=false)` at top of the JavaScript file.

## Live Editor

There is a web-based live editor for the #EChart JavaScript file: [Live Editor](https://echarts.apache.org/examples/en/editor.html?c=graph){:target="\_blank"}
