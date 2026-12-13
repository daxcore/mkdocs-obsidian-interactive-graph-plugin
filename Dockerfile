FROM squidfunk/mkdocs-material:latest

WORKDIR /notes

# Dependencies of the documentation. Installed before the plugin so changes to
# the source do not invalidate this layer.
COPY ./requirements.txt /notes/requirements.txt
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# DEV=ON installs the plugin from the local sources and needs the git history
# for setuptools-scm. Otherwise the released package from PyPI is used, pinned
# to PLUGIN_VERSION when the build arg is set.
ARG DEV=OFF
ARG PLUGIN_VERSION=""

COPY ./obsidian_interactive_graph /plugin/obsidian_interactive_graph
COPY ./pyproject.toml /plugin/pyproject.toml
COPY ./README.md /plugin/README.md
COPY ./.git/ /plugin/.git/

RUN if [ "$DEV" = "ON" ]; then \
        pip install --no-cache-dir /plugin/; \
    elif [ -n "$PLUGIN_VERSION" ]; then \
        pip install --no-cache-dir "mkdocs-obsidian-interactive-graph-plugin==$PLUGIN_VERSION"; \
    else \
        pip install --no-cache-dir mkdocs-obsidian-interactive-graph-plugin; \
    fi \
    && rm -rf /plugin

# Bundle the documentation so the image can be started without bind mounts.
COPY ./mkdocs.yml /notes/mkdocs.yml
COPY ./docs /notes/docs

EXPOSE 8000
CMD ["serve", "--dev-addr=0.0.0.0:8000"]
