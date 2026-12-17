"""Build the site using the pinned PaperMod submodule and check rendered pages."""

import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SiteTests(unittest.TestCase):
    @classmethod
    def build(cls, environment):
        output = tempfile.TemporaryDirectory()
        cls.addClassCleanup(output.cleanup)
        subprocess.run(
            ["hugo", "--noBuildLock", "--environment", environment, "--destination", output.name],
            cwd=ROOT, check=True, stdout=subprocess.DEVNULL,
        )
        return Path(output.name)

    @classmethod
    def setUpClass(cls):
        cls.site = cls.build("production")

    def test_tracking_and_ads_only_load_in_production(self):
        preview = self.build("development")
        for page in ("index.html", "posts/ai-paper-writing-guide/index.html"):
            live = (self.site / page).read_text(encoding="utf-8")
            local = (preview / page).read_text(encoding="utf-8")
            for script in ("googletagmanager.com/gtag/js", "adsbygoogle.js"):
                with self.subTest(page=page, script=script):
                    self.assertIn(script, live)
                    self.assertNotIn(script, local)

    def test_mermaid_loaded_once_only_on_pages_with_diagrams(self):
        articles = list((ROOT / "content/posts").glob("*.md"))
        self.assertTrue(articles)
        for article in articles:
            with self.subTest(article=article.stem):
                diagrams = article.read_text(encoding="utf-8").count("```mermaid")
                page = self.site / "posts" / article.stem / "index.html"
                html = page.read_text(encoding="utf-8")
                self.assertEqual(html.count("mermaid.esm.min.mjs"), int(diagrams > 0))
        self.assertNotIn("mermaid.esm.min.mjs", (self.site / "index.html").read_text(encoding="utf-8"))
