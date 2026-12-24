"""Keep the front page executable with no third-party packages."""
import io
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import noxforge

ROOT = Path(__file__).resolve().parent


class DocumentationTests(unittest.TestCase):
    def test_readme_matches_demo(self):
        with patch("sys.argv", ["noxforge", "demo"]), redirect_stdout(io.StringIO()) as out:
            noxforge.main()
        rows = [line for line in out.getvalue().splitlines() if line.startswith("|")]
        self.assertEqual(len(rows), 5)
        self.assertIn("\n".join(rows), (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_relative_links(self):
        for path in ROOT.glob("*.md"):
            content = path.read_text(encoding="utf-8")
            for target in re.findall(r'\]\(([^)]+)\)|href="([^"]+)"', content):
                link = "".join(target).partition("#")[0]
                if link and not link.startswith(("https://", "http://")):
                    with self.subTest(page=path.name, link=link):
                        self.assertTrue((ROOT / link).exists())

    def test_attachment_examples_fit(self):
        for filename in ("README.md", "README.fr.md"):
            self.assertIn("NoxForge", noxforge.attach(ROOT / filename))
