# Welcome
## Interactive Graph for Material for MkDocs

Plugin for Material for #MkDocs to draw an interactive graph like Obsidian.
The graph inside the sidebar is only available on non-mobile websites. The modal view via the button next to the light/dark mode switch works on all devices.

Source code located on GitHub [https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/](https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/){:target="\_blank"}.

The interactive graph is based on the Apache [[2-ECharts|ECharts]] open-source project. There is an example setup of the JavaScript available.
Feel free to adapt it to your needs.

## Three ways to use this plugin

There are three ways to get an interactive graph into your documentation:

1. **Variant 1 – Fork and deploy with GitHub Pages:** Fork this repository, add your pages and let the included workflow deploy them. See [[1-GitHubPages|GitHubPages]].
2. **Variant 2 – Fork and run with Docker Compose:** Fork or clone this repository and run the prebuilt Docker image with your own `mkdocs.yml` and `docs/`. See [[2-Docker|Docker]].
3. **Variant 3 – Integrate into an existing MkDocs project:** Install the plugin from PyPI and add the configuration and assets to your project. See [[3-Installation|Installation]] and [[1-Setup|Setup]].

## Concept

If you are interested in the idea of the implementation, please have a look here [[Concept]].

## References

Also have a look at [[References]] that lists all projects used.
