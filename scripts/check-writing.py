#!/usr/bin/env python3
"""Flag phrasing and structure that make a post read as AI-generated (see WRITING.md).

Usage:
    python3 scripts/check-writing.py _posts/2026/Q4/2026-12-07-Some-Post.md
    python3 scripts/check-writing.py            # every post

Prints file:line and the matching text. Exits 1 if anything was found.
Code blocks and front matter are skipped.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = [
    ("stock word", r"\b(delve|tapestry|landscape|realm|leverag\w*|harness\w*|unlock\w*|empower\w*|elevat\w*|foster\w*|seamless\w*|robust|cutting-edge|game.?changer|crucial|pivotal|paramount|comprehensive|holistic|synerg\w*|myriad|plethora|testament|underscore\w*|journey|embark\w*|genuinely|quietly)\b"),
    ("stock opener", r"in today.s|fast-paced|ever-evolving|ever-changing|in the world of|when it comes to|in this post,? we.ll|let.s (dive|delve|explore)|dive (deep )?into|here.s a comprehensive"),
    ("stock closer", r"in conclusion|to sum up|in summary|key takeaways?|final verdict|the bottom line|^remember,"),
    ("construction", r"\bnot just\b[^.]*,\s*(but|it)|isn.t about [^.]*\. it.s about|the (real|bigger) (question|win|shift|point)|that.s (exactly|the whole)|matters more than it (sounds|looks)|the result\?"),
    ("template block", r"^\*\*(the pro|the con|best for):?\*\*"),
    ("em dash", r"—"),
    ("emoji", r"[\U0001F300-\U0001FAFF☀-➿]"),
]


def body_lines(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        start = next(i for i in range(1, len(lines)) if lines[i].strip() == "---") + 1
    in_code = False
    for number, line in enumerate(lines[start:], start + 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            # Ignore link targets and inline code; only the prose matters
            yield number, re.sub(r"\]\([^)]*\)|`[^`]*`|https?://\S+", " ", line)


def main():
    paths = [Path(a) for a in sys.argv[1:]] or sorted((ROOT / "_posts").rglob("*.md"))
    found = 0
    for path in paths:
        for number, line in body_lines(path):
            for label, pattern in CHECKS:
                for match in re.finditer(pattern, line, re.IGNORECASE):
                    start = max(0, match.start() - 40)
                    snippet = line[start:match.end() + 40].strip()
                    print(f"{path}:{number}: [{label}] ...{snippet}...")
                    found += 1
    if found:
        print(f"\n{found} issue(s). See WRITING.md.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
