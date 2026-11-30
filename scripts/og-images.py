#!/usr/bin/env python3
"""Generate 1200x630 share images (Open Graph / Twitter cards) for every post.

Usage:
    python3 scripts/og-images.py            # new or changed posts only
    python3 scripts/og-images.py --force    # regenerate everything
    python3 scripts/og-images.py _posts/2026/Q4/2026-12-07-Some-Post.md

Writes assets/images/og/<slug>.png (slug = the post's filename without the date,
slugified the same way Jekyll's `slugify` filter does) plus assets/images/og/default.png,
and adds an `image:` block to the post's front matter if it doesn't have one, so
jekyll-seo-tag emits the og:image and large Twitter card tags. A post that already sets
`image:` (a screenshot or diagram, say) keeps it and gets no generated image.
Commit the PNGs: GitHub Pages can't run this at build time.

Needs python3 with PyYAML and Google Chrome (or Chromium) on the PATH.
"""

import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "_posts"
OUT = ROOT / "assets" / "images" / "og"
TEMPLATE = Path(__file__).resolve().parent / "og-template.html"
WIDTH, HEIGHT = 1200, 630

FILENAME = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-(.+)\.(md|markdown|html)$")


def slugify(text):
    """Match Jekyll's default `slugify`: lower case, runs of other characters become one hyphen."""
    return re.sub(r"[^0-9a-zÀ-￿]+", "-", text.lower()).strip("-")


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    return yaml.safe_load(text[3:end]) or {}


def add_image_front_matter(path, slug):
    """Insert an image block just before the closing front matter fence."""
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---", 3)
    block = (
        "\nimage:\n"
        f"  path: /assets/images/og/{slug}.png\n"
        "  width: 1200\n"
        "  height: 630"
    )
    path.write_text(text[:end] + block + text[end:], encoding="utf-8")


def title_size(title):
    n = len(title)
    if n <= 35:
        return 76
    if n <= 60:
        return 64
    if n <= 85:
        return 56
    return 48


def find_chrome():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("Chrome or Chromium not found on PATH.")


def config():
    return yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8")) or {}


def render(chrome, values, out_path, workdir):
    page = TEMPLATE.read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    src = Path(workdir) / "card.html"
    src.write_text(page, encoding="utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--window-size={WIDTH},{HEIGHT}",
            "--virtual-time-budget=6000",
            f"--screenshot={out_path}",
            src.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def post_values(path, meta):
    match = FILENAME.match(path.name)
    slug = slugify(match.group(4))
    posted = meta.get("date")
    if isinstance(posted, (datetime, date)):
        day = posted
    else:
        day = date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    categories = meta.get("categories") or []
    if isinstance(categories, str):
        categories = categories.split()
    title = str(meta.get("title", match.group(4).replace("-", " ")))
    meta_line = day.strftime("%-d %b %Y")
    if categories:
        meta_line += "  ·  " + " · ".join(str(c).replace("-", " ") for c in categories[:3])
    return slug, {
        "tab": html.escape(slug + ".md"),
        "meta": html.escape(meta_line),
        "title": html.escape(title),
        "title_size": str(title_size(title)),
    }


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv[1:]
    chrome = find_chrome()
    site = config()
    template_mtime = TEMPLATE.stat().st_mtime

    if args:
        posts = [Path(a).resolve() for a in args]
        force = True
    else:
        posts = sorted(p for p in POSTS.rglob("*") if p.is_file() and FILENAME.match(p.name))

    made = 0
    with tempfile.TemporaryDirectory() as workdir:
        default_png = OUT / "default.png"
        if force or not default_png.exists() or default_png.stat().st_mtime < template_mtime:
            description = site.get("tagline") or site.get("description", "")
            render(chrome, {
                "tab": "README.md",
                "meta": html.escape(description),
                "title": html.escape(site.get("title", "")),
                "title_size": "84",
            }, default_png, workdir)
            made += 1
            print(f"wrote {default_png.relative_to(ROOT)}")

        for path in posts:
            meta = front_matter(path)
            if meta.get("published") is False:
                continue
            slug, values = post_values(path, meta)
            if "image" in meta:
                image = meta["image"]
                image_path = image.get("path") if isinstance(image, dict) else image
                if image_path != f"/assets/images/og/{slug}.png":
                    continue  # the post has its own hand-picked image
            else:
                add_image_front_matter(path, slug)
                print(f"added image front matter to {path.relative_to(ROOT)}")
            png = OUT / f"{slug}.png"
            stale = not png.exists() or png.stat().st_mtime < max(path.stat().st_mtime, template_mtime)
            if not (force or stale):
                continue
            render(chrome, values, png, workdir)
            made += 1
            print(f"wrote {png.relative_to(ROOT)}")

    print(f"{made} image(s) generated." if made else "All share images are up to date.")


if __name__ == "__main__":
    main()
