import unittest
from policy import REPO, validate


class Policy(unittest.TestCase):
    def setUp(self):
        self.run_info = dict(event="release", conclusion="success", path=".github/workflows/release.yml",
                             display_title="orca-release-42", head_repository={"full_name": REPO},
                             head_sha="trusted")
        self.release = dict(id=42, published_at="now", tag_name="orca-v1.4.326-2",
                            draft=False, prerelease=False)
        self.args = ["workflow_run", self.run_info, self.release, "trusted", "trusted",
                     "1.4.326-2", "1.4.326-1", "1.4.326-2"]

    def test_docs(self):
        for event in ["push", "workflow_dispatch"]:
            self.args[0] = event
            with self.assertRaises(ValueError):
                validate(*self.args)
            self.assertEqual(validate(*self.args[:-1], self.args[-2]), "restore")

    def test_published(self):
        self.assertEqual(validate(*self.args), "sign")
        for idx, value in [(0, "release"), (3, "other"), (4, "other"), (5, "1.4.325-1"),
                           (6, "1.4.326-2"), (7, "1.4.326-3")]:
            args = self.args.copy()
            args[idx] = value
            with self.assertRaises(ValueError):
                validate(*args)
        for obj, field, bad in [(self.run_info, "event", "push"), (self.run_info, "conclusion", "failure"),
                                (self.release, "draft", True), (self.release, "prerelease", True),
                                (self.release, "id", 43), (self.release, "tag_name", "v1")]:
            old, obj[field] = obj[field], bad
            with self.assertRaises(ValueError):
                validate(*self.args)
            obj[field] = old


if __name__ == "__main__":
    unittest.main()
