from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import unittest

SITE = Path(__file__).resolve().parents[1] / "site"
PROJECTS = {"foodbridge", "accesscheck", "reliefmesh", "civiclens", "carbonwise", "learnequal"}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.headings = 0
        self.feed(path.read_text())

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "h1":
            self.headings += 1
        if tag in {"script", "form", "iframe"}:
            raise ValueError(f"Unexpected dynamic element {tag}")


class SiteTest(unittest.TestCase):
    def test_all_project_examples_listed(self):
        page = Page(SITE / "index.html")
        self.assertEqual({Path(link).stem for link in page.links if link.startswith("examples/")}, PROJECTS)

    def test_all_internal_links_and_anchors(self):
        for path in SITE.rglob("*.html"):
            with self.subTest(page=path.name):
                page = Page(path)
                self.assertEqual(page.headings, 1)
                self.assertEqual(len(page.ids), len(set(page.ids)))
                for link in page.links:
                    url = urlsplit(link)
                    if url.scheme:
                        self.assertEqual(url.scheme, "https")
                        continue
                    target = (path.parent / url.path).resolve() if url.path else path
                    if target.is_dir():
                        target /= "index.html"
                    self.assertTrue(target.is_relative_to(SITE))
                    self.assertTrue(target.is_file(), link)
                    if url.fragment:
                        self.assertIn(url.fragment, Page(target).ids)
