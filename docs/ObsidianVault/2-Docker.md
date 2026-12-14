# Variant 2: Fork and run with Docker Compose

Prebuilt images are published to the [GitHub Container Registry](https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/pkgs/container/mkdocs-obsidian-interactive-graph-plugin){:target="\_blank"} on every release, so the image does not have to be built locally.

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

The other ways to use the plugin are described in [[1-GitHubPages|Variant 1]] and [[3-Installation|Variant 3]].
