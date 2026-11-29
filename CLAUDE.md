# CLAUDE.md

Website for **IRIS Rheology Studio LLC** (IRIS Rheo-Hub rheology software). It is a static site built with [Zensical](https://zensical.org) and published to GitHub Pages automatically on every push to `main`.

The site owner is a rheology expert, not a web developer. Keep changes simple, explain what you changed in plain language, and never change the meaning of technical content without asking.

## Layout

```
docs/                 the website: one Markdown file per page
  index.md            home page (custom layout, see below)
  about/  software/  tutorials/  applications/
  images/             all images
  stylesheets/extra.css   colors and custom styling
zensical.toml         site name, menu (nav), theme settings
archive/              backup of the old Squarespace site: DO NOT EDIT
.github/workflows/deploy.yml   builds and publishes the site
```

## Common tasks

**Edit a page**: edit its file in `docs/`. The first line (`# Title`) is the page title.

**Add a page**:
1. Create the `.md` file in the right section folder, e.g. `docs/tutorials/creep.md`, starting with `# Title`.
2. Add it to `nav` in `zensical.toml` in the right place. A page not listed in `nav` will not appear in the menu.

**Rename or remove a page**: update `nav` in `zensical.toml` and search `docs/` for links to it (`grep -rn "page-name.md" docs/`).

**Add an image**:
1. Put the file in `docs/images/` with a short, descriptive name without spaces (e.g. `creep-recovery.png`).
2. Reference it relative to the page: from `docs/tutorials/x.md` use `![What it shows](../images/creep-recovery.png)`.
3. To set the size, add a width in pixels: `![...](../images/creep-recovery.png){ width="400" }`.
4. Always write a short description in the `[...]` (for screen readers).

**Side-by-side figures**: wrap consecutive images in a figure row:
```markdown
<div class="figure-row" markdown>

![Stage 1](../images/a.png)

![Stage 2](../images/b.png)

</div>
```

**Links**: link to other pages by file path, e.g. `[Models](../software/models.md)`, never by web address. The build checks these links.

**Math and symbols**: use Unicode for simple symbols (ω, τ, G′, G″, °C). For equations use LaTeX: `$G'(\omega)$` inline or `$$ ... $$` on its own lines.

**"Coming soon" pages** use:
```markdown
!!! info "Coming soon"
    This page is in preparation.
```

**Home page** (`docs/index.md`): uses custom HTML wrappers (`hero`, `home-links`) styled in `extra.css`. It is designed to fit on one laptop screen without scrolling, so keep additions short.

## Preview and check

```bash
uv sync                      # first time only
uv run zensical serve        # preview at http://localhost:8000, reloads on save
uv run zensical build --clean   # full build; must finish with "No issues found"
```

Always run the build before committing and fix any reported issues.

## Publishing

Pushing to `main` publishes the site (takes about a minute; progress is under the repository's **Actions** tab). Do not push without the owner's go-ahead. Use clear commit messages describing what changed on the site.

## Rules

- Do not edit anything in `archive/`.
- Do not change the theme, colors, or menu structure unless asked.
- Do not change technical content (equations, model names, parameters, citations) without asking. Fixing obvious typos is fine.
- The Zensical version is pinned in two places, `pyproject.toml` and `.github/workflows/deploy.yml`. Change both together, and only on purpose.
- Publications: PDFs are not stored in this repository. Link to them on Zenodo (`https://zenodo.org/records/<id>/files/<file>?download=1`) or by DOI (`https://doi.org/...`).
