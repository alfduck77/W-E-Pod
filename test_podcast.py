import unittest

from podcast import check_length, episode_notes, link_problems


def episode(url="https://www.wsj.com/a", words=1750):
    return {"summary": "Summary", "intro": "", "outro": "",
            "stories": [{"title": "Is it over?", "narration": "word " * words,
                         "sources": [{"label": "WSJ", "url": url}, {"label": "AP", "url": "https://apnews.com/b"}]}]}


class PodcastTests(unittest.TestCase):
    def test_article_links(self):
        self.assertIn('<li>Is it over? (<a href="https://www.wsj.com/a">WSJ</a>; <a href="https://apnews.com/b">AP</a>)</li>',
                      episode_notes(episode()))

    def test_no_em_dashes(self):
        data = episode()
        data["stories"][0]["sources"][0]["label"] = "WSJ — Greg Ip, Room to Run"
        notes = episode_notes(data)
        self.assertIn(">WSJ: Greg Ip, Room to Run</a>", notes)
        self.assertNotIn("—", notes)

    def test_search_pages_are_reported(self):
        for url in ("https://www.google.com/search?q=x", "https://news.google.com/search?q=x", "https://www.bing.com/search?q=x",
                    "https://duckduckgo.com/?q=x", "https://www.wsj.com/search?query=x", "https://www.nytimes.com/search?query=x"):
            self.assertEqual(link_problems(episode(url)), ["Story 1, Is it over?: WSJ links to a search page."])

    def test_story_needs_an_article(self):
        data = episode("https://www.wsj.com/")
        self.assertEqual(link_problems(data), [])
        data["stories"][0]["sources"].pop()
        self.assertEqual(link_problems(data), ["Story 1, Is it over?: no link to an article."])

    def test_ordinary_pages_pass(self):
        for url in ("https://blog.google/technology/ai/x", "https://finance.yahoo.com/news/x", "https://cloud.google.com/blog/x",
                    "https://www.economist.com/the-world-in-brief", "https://www.nasa.gov/search-for-life/x"):
            self.assertEqual(link_problems(episode(url)), [])

    def test_length(self):
        check_length(episode(), 600)
        for seconds in (300, 1000):
            with self.assertRaises(ValueError):
                check_length(episode(), seconds)


if __name__ == "__main__":
    unittest.main()
