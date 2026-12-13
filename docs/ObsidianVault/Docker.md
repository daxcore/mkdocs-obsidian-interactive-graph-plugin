# Docker

## Prebuilt image

Images are published to the [GitHub Container Registry](https://github.com/daxcore/mkdocs-obsidian-interactive-graph-plugin/pkgs/container/mkdocs-obsidian-interactive-graph-plugin) on every release:

```sh
docker run --rm -p 8000:8000 ghcr.io/daxcore/mkdocs-obsidian-interactive-graph-plugin:latest
```

The image contains this documentation and serves it at http://localhost:8000. Available tags are `latest`, `<major>.<minor>` and the full version (e.g. `0.4.0`).

## Own documentation

Adapt the `.env` and `mkdocs.yml` files to your needs, then pull the image and start the container:

```sh
docker compose pull
docker compose up -d
```

`compose.yml` mounts `mkdocs.yml` and `docs/` from the checkout into the published image, so the container always uses the local pages and configuration.

## Development

Build the image from the local sources:

```sh
docker compose -f compose.yml -f compose.dev.yml up --build
```

`compose.dev.yml` sets `DEV=ON`, which installs the plugin from the local checkout instead of PyPI.
