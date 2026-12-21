import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from memfind.index import split_sections

DOC = "---\na: 1\n---\nintro line\n# A\nfirst\n## B\nsecond\n```\n# not a heading\n```\n# C\n"

class SplitTest(unittest.TestCase):
    def test_sections_and_chain(self):
        s = split_sections(DOC, 3, 50)
        self.assertEqual([x["heading"] for x in s], ["(top)", "A", "A › B", "C"])
        self.assertEqual(s[0]["gist"], "intro line")
        self.assertEqual(s[2]["gist"], "second")

    def test_code_fence_heading_ignored(self):
        s = split_sections(DOC, 3, 50)
        self.assertNotIn("not a heading", [x["heading"] for x in s])

class BulletSplitTest(unittest.TestCase):
    def test_long_headingless_file_splits_per_bullet(self):
        doc = "# Log\n" + "\n".join(f"- **item {i}** " + "x" * 200 for i in range(30))
        s = split_sections(doc, 3, 50, bullet_limit=3000)
        self.assertEqual(len(s), 30)
        self.assertTrue(s[5]["heading"].startswith("Log › item 5"))

if __name__ == "__main__":
    unittest.main()
