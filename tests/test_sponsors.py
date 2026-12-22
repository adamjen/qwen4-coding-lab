"""Keep the public payment destinations and frequencies consistent."""
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SponsorLinks(unittest.TestCase):
    def test_checkout_links(self):
        funding = (ROOT / ".github/FUNDING.yml").read_text(encoding="utf-8")
        self.assertEqual(funding.strip(), "github: aryan0078")
        page = (ROOT / "docs/index.html").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name, frequency in (("sponsor", "recurring"), ("coffee", "one-time")):
            url = f"https://github.com/sponsors/aryan0078?frequency={frequency}"
            self.assertIn(f'<a id="{name}" href="{url}">', page)
            self.assertIn(f"docs/assets/{name}.svg)]({url})", readme)
