import unittest
from story_check import check, digest


def reviewed(title, narration, topics, allowed=None):
    story = {"title": title, "narration": narration}
    story["review"] = {"topics": topics, "approved": True,
                       "allowed_cross_references": allowed or [], "sha256": digest(story)}
    return story


def sample():
    return {"stories": [
        reviewed("Optimum restructuring", "Optimum entered bankruptcy. JPMorgan expects repayment.",
                 ["Optimum", "JPMorgan"]),
        reviewed("StubHub disputes", "StubHub faces a challenge. Schumer asked for changes.",
                 ["StubHub", "Schumer"]),
    ]}


class StoryCheckTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(check(sample()), [])

    def test_interleaving_fails_even_with_fresh_hash(self):
        data = sample()
        story = data["stories"][0]
        story["narration"] += " Schumer asked StubHub to change its rules."
        story["review"]["sha256"] = digest(story)
        self.assertTrue(any("possible material" in x for x in check(data)))

    def test_wrong_opening_fails(self):
        data = sample()
        data["stories"][0]["narration"] = "StubHub faces a challenge."
        self.assertTrue(any("opening" in x for x in check(data)))

    def test_edit_after_review_fails(self):
        data = sample()
        data["stories"][0]["narration"] += " A new sentence."
        self.assertTrue(any("stale" in x for x in check(data)))

    def test_unapproved_fails(self):
        data = sample()
        data["stories"][0]["review"]["approved"] = False
        self.assertTrue(any("not been approved" in x for x in check(data)))

    def test_duplicate_passage_fails(self):
        data = sample()
        shared = "The committee will meet again on Monday to discuss the proposal."
        for story in data["stories"]:
            story["narration"] += " " + shared
            story["review"]["sha256"] = digest(story)
        self.assertTrue(any("Repeated nine-word" in x for x in check(data)))

    def test_explicit_cross_reference(self):
        data = sample()
        story = data["stories"][0]
        story["narration"] += " Schumer commented on the case."
        story["review"]["allowed_cross_references"] = ["StubHub disputes"]
        story["review"]["sha256"] = digest(story)
        self.assertEqual(check(data), [])


if __name__ == "__main__":
    unittest.main()
