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
        # The order that matters is games above tools, not which group is first:
        # a longer game of its own may sit above both.
        page = build.render(self.data)
        names = [group["name"] for group in self.data["groups"]]
        self.assertIn("Games", names)
        self.assertIn("Tools", names)
        self.assertLess(names.index("Games"), names.index("Tools"))
        self.assertLess(page.index(">Games<"), page.index(">Tools<"))

    def test_the_page_has_one_visit_counter(self):
        page = build.render(self.data)
        tag = ('<script data-goatcounter="https://coldstartkits.goatcounter.com/count" '
               'async src="//gc.zgo.at/count.js"></script>')
        self.assertEqual(page.count(tag), 1)
        self.assertEqual(page.count('data-goatcounter='), 1)

    def test_the_committed_page_is_the_one_the_build_makes(self):
        # Editing index.html by hand, or adding something to sites.json and
        # forgetting to rebuild, leaves the two disagreeing. This is the check
        # that notices, on the page that has to stay true.
        committed = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        self.assertEqual(build.render(self.data), committed)


class ThePreviewCard(unittest.TestCase):
    """The card and the page have to say the same thing.

    The card is what people see before they click, so its sentence and the
    page's og:description are the same constant. These tests hold that, and
    hold the counts to the list rather than to a number typed into a picture.
    """

    SENTENCE = ("Free tools and games for people who make things. "
                "No accounts, no signup, nothing to install.")

    def setUp(self):
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest("Pillow is not installed here; the card is checked where it is")
        self.data = build.load()
        self.page = build.render(self.data)

    def test_the_description_is_the_agreed_sentence(self):
        self.assertEqual(build.DESCRIPTION, self.SENTENCE)
        self.assertIn('<meta property="og:description" content="%s">' % self.SENTENCE, self.page)
        self.assertIn('<meta name="twitter:description" content="%s">' % self.SENTENCE, self.page)
        self.assertIn('<meta name="description" content="%s">' % self.SENTENCE, self.page)

    def test_the_card_tags_point_at_the_png(self):
        self.assertIn('<meta property="og:image" content="https://coldstartkits.github.io/front-door.png">',
                      self.page)
        self.assertIn('<meta name="twitter:image" content="https://coldstartkits.github.io/front-door.png">',
                      self.page)
        self.assertIn('<meta property="og:image:width" content="1200">', self.page)
        self.assertIn('<meta property="og:image:height" content="630">', self.page)
        self.assertIn('<link rel="canonical" href="https://coldstartkits.github.io/">', self.page)

    def test_the_card_counts_come_from_the_list(self):
        import make_card
        labels = make_card.card_labels(self.data)
        self.assertEqual(len(labels), len(self.data["groups"]))
        for group, label in zip(self.data["groups"], labels):
            self.assertIn(make_card.number_word(len(group["items"])), label.lower())

    def test_one_more_game_changes_the_card_by_itself(self):
        import copy
        import make_card
        grown = copy.deepcopy(self.data)
        games = next(g for g in grown["groups"] if g["name"] == "Games")
        games["items"].append({
            "name": "A fourth game", "what": "x",
            "url": "https://coldstartkits.github.io/fourth/", "added": "2026-12-20"})
        expected = make_card.number_word(len(games["items"])).capitalize()
        index = grown["groups"].index(games)
        self.assertEqual(make_card.card_labels(grown)[index], expected + " " + games["units"])

    def test_the_committed_card_is_the_one_the_data_makes(self):
        import make_card
        committed = open(os.path.join(ROOT, "front-door.png"), "rb").read()
        handle = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        make_card.render(self.data, handle.name)
        self.assertEqual(open(handle.name, "rb").read(), committed,
                         "front-door.png does not match sites.json: run python3 make_card.py")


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
