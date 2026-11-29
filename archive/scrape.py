# /// script
# requires-python = ">=3.13"
# dependencies = ["requests", "beautifulsoup4", "markdownify", "loguru", "playwright"]
# ///
"""Scrape the Squarespace site into Markdown + images, as a backup and migration source.

Squarespace's "Fluid Engine" layout floats image blocks on top of a long text block at
absolute grid positions, so HTML order != visual order. We render each page in Chrome at
desktop width and move every floating image into the text block just before the first
paragraph that starts below it, so the Markdown reads in the order visitors see.

Output (under scraped/):
  html/<slug>.html     raw page HTML (full backup)
  pages/<slug>.md      main content converted to Markdown, images pointing at ../images/
  images/<file>        every image referenced by the pages
  links.tsv            every link found: page, kind (internal/external/pdf/doi/mailto), text, url
"""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from loguru import logger
from markdownify import markdownify

SITE = "https://www.iris-rheo-hub.com"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "scraped")
HEADERS = {"User-Agent": "Mozilla/5.0 (site-migration-backup)"}

session = requests.Session()
session.headers.update(HEADERS)


def page_urls() -> list[str]:
    xml = session.get(f"{SITE}/sitemap.xml", timeout=30).text
    return re.findall(r"<loc>(https://www\.iris-rheo-hub\.com[^<]*)</loc>", xml)


def slug_of(url: str) -> str:
    path = urlparse(url).path.strip("/")
    return path or "home"


def image_filename(src: str) -> str:
    """Squarespace image URLs end in a readable filename; keep it, prefixed by the asset id for uniqueness."""
    parts = urlparse(src).path.split("/")
    name = unquote(parts[-1]).replace("+", " ").replace(" ", "-")
    asset_id = parts[-2][:8] if len(parts) >= 2 else "img"
    return f"{asset_id}-{name}"


def download_image(src: str, images_dir: Path) -> str:
    fname = image_filename(src)
    dest = images_dir / fname
    if not dest.exists():
        r = session.get(src.split("?")[0], timeout=60)  # no ?format= -> original resolution
        r.raise_for_status()
        dest.write_bytes(r.content)
        logger.debug(f"  image {fname} ({len(r.content) // 1024} KB)")
    return fname


def classify(href: str) -> str:
    if href.startswith("mailto:"):
        return "mailto"
    low = href.lower()
    if "doi.org/" in low:
        return "doi"
    if low.split("?")[0].endswith(".pdf") or "/s/" in urlparse(href).path:  # /s/ = Squarespace file storage
        return "pdf"
    if urlparse(href).netloc in ("", "www.iris-rheo-hub.com", "iris-rheo-hub.com"):
        return "internal"
    return "external"


# Runs in the browser: move each floating image block into the text flow by vertical position.
REORDER_JS = """
() => {
  const textSel = 'p, h1, h2, h3, h4, h5, h6, ul, ol, blockquote, pre';
  let moved = 0;
  for (const grid of document.querySelectorAll('.fluid-engine')) {
    const blocks = [...grid.querySelectorAll(':scope > .fe-block')];
    const textEls = blocks
      .filter(b => b.querySelector('.html-block'))
      .flatMap(b => [...b.querySelectorAll('.sqs-html-content > ' + textSel)]);
    if (!textEls.length) continue;
    const imgs = blocks
      .filter(b => b.querySelector('img') && !b.querySelector('.html-block'))
      .map(b => ({ b, r: b.getBoundingClientRect() }))
      .sort((a, c) => (a.r.top - c.r.top) || (a.r.left - c.r.left));
    const tops = textEls.map(e => ({ e, top: e.getBoundingClientRect().top }));
    for (const { b, r } of imgs) {
      const next = tops.find(t => t.top >= r.top - 4);
      const anchor = next ? next.e : null;
      const parent = anchor ? anchor.parentNode : textEls[textEls.length - 1].parentNode;
      const img = b.querySelector('img');
      const p = document.createElement('p');
      p.appendChild(img.cloneNode(true));
      parent.insertBefore(p, anchor);
      b.remove();
      moved++;
    }
  }
  return moved;
}
"""


def render_in_flow(url: str, browser) -> tuple[str, int]:
    page = browser.new_page(viewport={"width": 1400, "height": 1000})
    page.goto(url, wait_until="networkidle")
    moved = page.evaluate(REORDER_JS)
    html = page.content()
    page.close()
    return html, moved


def scrape_page(url: str, links: list[tuple], browser) -> dict:
    slug = slug_of(url)
    html = session.get(url, timeout=30).text
    (OUT / "html" / f"{slug}.html").write_text(html)  # untouched original for the backup
    html, moved = render_in_flow(url, browser)

    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else slug
    main = soup.find("main", id="page") or soup.body

    # Images: Squarespace lazy-loads via data-src / data-image; normalise to local files.
    n_images = 0
    for img in main.find_all("img"):
        src = img.get("data-src") or img.get("data-image") or img.get("src") or ""
        if "squarespace-cdn.com" not in src:
            continue
        fname = download_image(src, OUT / "images")
        img.attrs = {"src": f"../images/{fname}", "alt": img.get("alt", "")}
        n_images += 1
    # Drop noscript duplicates of images and other non-content.
    for tag in main.find_all(["noscript", "script", "style", "svg"]):
        tag.decompose()

    for a in main.find_all("a", href=True):
        href = urljoin(SITE, a["href"]) if a["href"].startswith("/") else a["href"]
        links.append((slug, classify(href), a.get_text(" ", strip=True), href))

    md = markdownify(str(main), heading_style="ATX", bullets="-")
    md = re.sub(r"\n{3,}", "\n\n", md).strip()
    (OUT / "pages" / f"{slug}.md").write_text(f"<!-- source: {url} -->\n# {title}\n\n{md}\n")
    return {"slug": slug, "images": n_images, "moved": moved, "words": len(md.split())}


def main() -> None:
    for d in ("html", "pages", "images"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    urls = page_urls()
    logger.info(f"{len(urls)} pages in sitemap")

    from playwright.sync_api import sync_playwright

    links: list[tuple] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")  # uses installed Google Chrome
        for url in urls:
            stats = scrape_page(url, links, browser)
            logger.info(
                f"{stats['slug']:<20} {stats['words']:>6} words {stats['images']:>3} images"
                f" ({stats['moved']} moved into text flow)"
            )
        browser.close()

    with open(OUT / "links.tsv", "w") as f:
        f.write("page\tkind\ttext\turl\n")
        for row in links:
            f.write("\t".join(c.replace("\t", " ") for c in row) + "\n")

    kinds: dict[str, int] = {}
    for _, kind, _, _ in links:
        kinds[kind] = kinds.get(kind, 0) + 1
    n_img = len(list((OUT / "images").iterdir()))
    logger.success(f"Done: {len(urls)} pages, {n_img} unique images, links by kind: {kinds}")


if __name__ == "__main__":
    main()
