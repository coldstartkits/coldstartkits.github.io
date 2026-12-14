import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import build  # noqa: E402


class ThePage(unittest.TestCase):
    def setUp(self):
        self.data = build.load()

    def test_everything_in_the_list_is_on_the_page(self):
        page = build.render(self.data)
        for group in self.data["groups"]:
            for item in group["items"]:
                self.assertIn(item["url"], page)
                self.assertIn(item["name"], page)
                self.assertIn("Live since %s" % build.pretty_day(item["added"]), page)

    def test_games_come_before_tools(self):
        page = build.render(self.data)
        names = [group["name"] for group in self.data["groups"]]
        self.assertEqual(names[0], "Games")
        self.assertLess(page.index(">Games<"), page.index(">Tools<"))

    def test_the_committed_page_is_the_one_the_build_makes(self):
        # Editing index.html by hand, or adding something to sites.json and
        # forgetting to rebuild, leaves the two disagreeing. This is the check
        # that notices, on the page that has to stay true.
        committed = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        self.assertEqual(build.render(self.data), committed)


class BadData(unittest.TestCase):
    def write(self, data):
        handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump(data, handle)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return handle.name

    def test_an_entry_without_an_added_date_is_refused(self):
        path = self.write({"groups": [{"name": "G", "items": [
            {"name": "x", "what": "y", "url": "https://example.com/"}]}]})
        with self.assertRaises(build.BadEntry):
            build.load(path)

    def test_a_duplicate_url_is_refused(self):
        item = {"name": "x", "what": "y", "url": "https://example.com/", "added": "2026-12-14"}
        path = self.write({"groups": [{"name": "G", "items": [item, dict(item)]}]})
        with self.assertRaises(build.BadEntry):
            build.load(path)

    def test_a_page_that_is_not_https_is_refused(self):
        path = self.write({"groups": [{"name": "G", "items": [
            {"name": "x", "what": "y", "url": "http://example.com/", "added": "2026-12-14"}]}]})
        with self.assertRaises(build.BadEntry):
            build.load(path)


if __name__ == "__main__":
    unittest.main()
