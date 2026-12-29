from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import unittest

SITE = Path(__file__).resolve().parents[1] / "site"
PROJECTS = {"foodbridge", "accesscheck", "reliefmesh", "civiclens", "carbonwise", "learnequal"}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        rel = path.relative_to(SITE)
        self.allowed = {
            "farmers/index.html": ("farm.js", "resources.js", "../scale.js"),
            "index.html": ("career.js", "scale.js"),
            "projects.html": ("model.js", "predict.js", "demos.js", "scale.js"),
            "work/pricing.html": ("../scale.js", "../walk.js", "../rule.js"),
            "work/triage.html": ("../scale.js", "../walk.js", "../model.js", "../predict.js", "../evaluation.js"),
        }.get(rel.as_posix(), ("../walk.js", "../scale.js") if rel.parent == Path("work") else ("../scale.js",))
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
        if tag == "img":
            self.links.append(attrs["src"])
        if tag == "script" and urlsplit(attrs.get("src", "")).path in self.allowed:
            self.links.append(attrs["src"])
        elif tag in {"script", "form", "iframe"}:
            raise ValueError(f"Unexpected dynamic element {tag}")


class SiteTest(unittest.TestCase):
    def test_all_project_examples_listed(self):
        page = Page(SITE / "projects.html")
        self.assertEqual({Path(link).stem for link in page.links if link.startswith("examples/")}, PROJECTS)

    def test_evaluation_uses_project_fixtures(self):
        import json
        script = (SITE / "evaluation.js").read_text()
        fixtures, _ = json.JSONDecoder().raw_decode(script.split("const cases=", 1)[1])
        for key in ("eval", "challenge"):
            data = (SITE.parent / "projects/triage" / (key + ".tsv")).read_text()
            self.assertEqual(fixtures[key], [row.split("\t") for row in data.splitlines()])

    def test_engineering_stories(self):
        page = Page(SITE / "index.html")
        stories = {Path(link).stem for link in page.links if link.startswith("work/")}
        self.assertEqual(stories, {"pricing", "triage", "feedback", "credit", "commerce",
                                   "schema", "migration", "rollback"})
        for case in stories:
            self.assertIn("../walk.js", Page(SITE / "work" / (case + ".html")).links)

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


class FarmerToolsTest(unittest.TestCase):
    def test_directory_matches_browser(self):
        source = (SITE.parent / "projects/raita/resources.json").read_text()
        self.assertEqual((SITE / "farmers/resources.js").read_text(), "const resources = " + source)

    def test_page_uses_only_local_scripts(self):
        html = (SITE / "farmers/index.html").read_text()
        self.assertIn("script-src 'self'", html)
        self.assertEqual(html.count("<script"), 3)
        self.assertIn('src="farm.js"', html)
        self.assertIn('src="resources.js"', html)
