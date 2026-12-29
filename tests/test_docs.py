"""Check relative links without relying on local-only notes or build outputs."""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class DocumentationTest(unittest.TestCase):
    def test_public_links(self):
        notes = ROOT / "docs/progress.md"
        pages = [
            ROOT / "README.md",
            ROOT / "CONTRIBUTING.md",
            ROOT / "assets/music/README.md",
            *sorted((ROOT / "docs").glob("*.md")),
        ]
        for page in pages:
            if page == notes:
                continue
            text = page.read_text(encoding="utf8")
            for link in re.findall(r"\]\(([^)\s]+)\)", text):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                with self.subTest(page=page.name, link=link):
                    target = (page.parent / unquote(url.path)).resolve()
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertNotEqual(target, notes)
                    self.assertNotIn(target.relative_to(ROOT).parts[:1], [("dist",), (".cache",)])
                    self.assertTrue(target.exists(), f"Missing link target: {target}")
