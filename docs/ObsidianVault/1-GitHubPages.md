# Variant 1: Fork and deploy with GitHub Pages

The easiest way to get your own documentation online is to fork this repository and use the included GitHub Actions workflow to deploy it to GitHub Pages. The site URL, repository URL and "edit" links are derived automatically from your fork and its default branch, so no changes to `mkdocs.yml` are required:

1. Fork the repository.
2. Add your Markdown files (e.g. an Obsidian vault) to `docs/ObsidianVault/`.
3. Enable GitHub Pages for the repository (only once):
   - **Settings → Pages → Source: GitHub Actions**, or
   - add a `PAGES_TOKEN` secret containing a personal access token with Pages write permission, so the workflow enables Pages automatically.

   GitHub does not allow the automatic `GITHUB_TOKEN` to create a Pages site, so this one-time step (or the token) cannot be avoided.
4. Push your changes to the default branch. The workflow in `.github/workflows/ci.yml` runs the tests, builds the plugin, builds the documentation with `mkdocs build` and deploys it with `actions/deploy-pages`.

After the first successful run your documentation is available at `https://<your-username>.github.io/<your-repo>/`.

**Note:** If Pages was previously configured to deploy from the `gh-pages` branch, switch the source to **GitHub Actions** once. The old `gh-pages` branch is no longer used.

**PyPI:** The release job only runs in the upstream repository `daxcore/mkdocs-obsidian-interactive-graph-plugin` and only for tags. In a fork it is skipped, so pushing branches or tags will never publish anything to PyPI.

The other ways to use the plugin are described in [[2-Docker|Variant 2]] and [[3-Installation|Variant 3]].
