# IRIS Rheology Studio website

The website for IRIS Rheology Studio LLC.

- **Live site:** https://iris-rheology.github.io/iris-rheo-hub/
- **Built with:** [Zensical](https://zensical.org). Each page is a plain text file written in Markdown.
- **Publishing:** automatic. Every change saved to the `main` branch is live about a minute later.

## Where things are

| What | Where |
|---|---|
| Page text | `docs/`, one `.md` file per page |
| Home page | `docs/index.md` |
| Images | `docs/images/` |
| Menu (which pages appear, and in what order) | `nav` in `zensical.toml` |
| Colors and styling | `docs/stylesheets/extra.css` |
| Backup of the old Squarespace site | `archive/` (**do not edit**) |

Pages by section:

```
docs/about/          About IRIS, Purpose, Contact
docs/software/       Functions, Models, Getting Started, Licenses, Agreements, FAQ
docs/tutorials/      Tutorials intro, Basics, Graph Layout, Time–Temperature, ...
docs/applications/   Extrusion, 3D Printing, Bitumen, Stretching
```

---

## Editing a page

### Option A: on the GitHub website (no installation needed)

1. Go to https://github.com/iris-rheology/iris-rheo-hub and open the `docs` folder.
2. Click the page you want to change, e.g. `software` → `models.md`.
3. Click the **pencil icon** (✏️ "Edit this file") at the top right of the file.
4. Make your changes. The **Preview** tab shows roughly how it will look.
5. Click **Commit changes…**, write a short note about what you changed (e.g. "Fix typo on Models page"), and click **Commit changes** again.

The site updates about a minute later.

### Option B: on your computer with Claude Code

1. Open the project folder in Claude Code.
2. Describe the change, e.g. *"On the Models page, add a paragraph about the Cross model after the Carreau section."*
3. Look at the preview (see [Checking your changes](#checking-your-changes)), then ask Claude to commit and push.

Claude reads `CLAUDE.md` in this folder, which explains how the site is organized.

### Markdown basics

```markdown
# Page title              (only one per page, on the first line)
## Section heading
### Smaller heading

Plain paragraph text. Leave an empty line between paragraphs.

**bold**   *italic*

- a bullet point
- another bullet point

1. a numbered item
2. another numbered item

[link to another page](../software/models.md)
[link to a website](https://www.youtube.com/...)
```

Greek letters and symbols can be typed directly: ω, τ, η, G′, G″, °C.

---

## Adding an image

### 1. Upload the image file

**On the GitHub website:** open `docs/images/`, click **Add file → Upload files**, drag the image in, and click **Commit changes**.

**On your computer:** copy the file into the `docs/images/` folder.

Use a short name **without spaces**, for example `creep-recovery.png` rather than `Creep Recovery FINAL (2).png`.

### 2. Put the image on a page

Add this line where the image should appear:

```markdown
![Creep and recovery of a polystyrene melt](../images/creep-recovery.png)
```

- The text in `[ ]` describes the image for people using screen readers. Keep it short.
- The `../images/` part is needed for every page inside a section folder (`about/`, `software/`, `tutorials/`, `applications/`). On the home page (`docs/index.md`), use `images/creep-recovery.png` without the `../`.

### 3. Optional: set the size

Add a width in pixels right after the image:

```markdown
![Creep and recovery](../images/creep-recovery.png){ width="400" }
```

Smaller number = smaller image. 300–500 suits most figures.

### Several images side by side

```markdown
<div class="figure-row" markdown>

![Stage 1](../images/stage-1.png)

![Stage 2](../images/stage-2.png)

![Stage 3](../images/stage-3.png)

</div>
```

### Figure caption

Put the caption in italics on the line after the image:

```markdown
![Master curve](../images/master-curve.png)

*Figure 1: Master curve of polystyrene at 181 °C.*
```

---

## Adding a new page

1. Create a new `.md` file in the right section folder, e.g. `docs/tutorials/creep.md`. Start it with a title line: `# Creep and Recovery`.
2. Open `zensical.toml` and add the file to the menu (`nav`) in the place where it should appear:

   ```toml
   { "Tutorials" = [
     "tutorials/index.md",
     "tutorials/basics.md",
     "tutorials/creep.md",      # ← new page
     ...
   ```

A page that is not listed in `nav` will not show up in the menu.

---

## Checking your changes

### After saving a change on GitHub

1. Go to the **Actions** tab: https://github.com/iris-rheology/iris-rheo-hub/actions
2. The top entry is your change:
   - 🟡 yellow circle = still building (usually under a minute)
   - ✅ green check = **it worked**, the site is updated
   - ❌ red X = **something went wrong**, and the live site still shows the previous version. Click the entry to see the error, or ask Claude to look at it.
3. Open the live site and look at the page. If you still see the old version, reload with **Cmd+Shift+R** (Mac) or **Ctrl+Shift+R** (Windows) to skip the browser's saved copy.

### Previewing on your computer before publishing

This needs [uv](https://docs.astral.sh/uv/) installed (one time).

```bash
uv sync                    # one time: installs Zensical
uv run zensical serve      # starts the preview
```

Open http://localhost:8000. The preview updates every time you save a file. Press **Ctrl+C** in the terminal to stop it.

To check the whole site for problems (such as broken links between pages):

```bash
uv run zensical build --clean
```

It should end with **"No issues found"**.

### Undoing a change

Every change is saved in the history, so nothing is lost. To go back, ask Claude *"undo the last change to the website"*, or find the change under **Commits** on GitHub.
