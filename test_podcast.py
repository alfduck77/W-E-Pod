import unittest

from podcast import check_length, episode_notes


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

    def test_length(self):
        check_length(episode(), 600)
        for seconds in (300, 1000):
            with self.assertRaises(ValueError):
                check_length(episode(), seconds)


if __name__ == "__main__":
    unittest.main()
