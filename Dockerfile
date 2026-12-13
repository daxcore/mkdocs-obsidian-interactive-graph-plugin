FROM squidfunk/mkdocs-material:latest

WORKDIR /notes

COPY ./obsidian_interactive_graph /plugin/obsidian_interactive_graph

COPY ./pyproject.toml /plugin/pyproject.toml

COPY ./README.md /plugin/README.md

COPY ./.git/ /plugin/.git/

ARG DEV

RUN if [[ "$DEV" == "ON" ]]; then pip install /plugin/; else pip install mkdocs-obsidian-interactive-graph-plugin; fi

COPY ./requirements.txt /notes/requirements.txt

RUN pip install --upgrade -r requirements.txt
