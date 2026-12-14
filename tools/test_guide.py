import json
import tempfile
import unittest
from pathlib import Path

from guide import Guide


class NavigationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.data = json.loads((Path(__file__).resolve().parents[1] /
                                "example/map.json").read_text(encoding="utf-8"))
        for item in self.data["modules"]:
            card = self.root / item["card"]
            card.parent.mkdir(parents=True)
            card.write_bytes(b"test")

    def load(self):
        path = self.root / "index.json"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        return Guide(path)

    def test_example(self):
        self.assertEqual(self.load().check(), {"passed": 8})

    def test_cycle(self):
        self.data["modules"][1]["uses"].append(
            dict(provider="alerts", kind="test", basis="alerts/card.md"))
        self.assertEqual(self.load().find(impact="alerts")["ids"], ["loans", "calendar"])

    def test_missing_entry(self):
        (self.root / "loans/card.md").unlink()
        with self.assertRaises(FileNotFoundError):
            self.load()

    def test_outside_root(self):
        self.data["modules"][0]["card"] = "../private"
        with self.assertRaises(ValueError):
            self.load()

    def test_duplicate_owner(self):
        self.data["modules"][1]["area"] = "alerts"
        with self.assertRaises(ValueError):
            self.load()

    def test_specific_path(self):
        self.data["modules"][1]["area"] = "alerts/sub"
        self.assertEqual(self.load().find(path="alerts/sub/x")["ids"], ["loans"])

    def test_unknown_dependency(self):
        self.data["modules"][0]["uses"][0]["provider"] = "unknown"
        with self.assertRaises(ValueError):
            self.load()

    def test_budget_never_truncates(self):
        self.data["byte_limit"] = 5
        guide = self.load()
        result = guide.find(task="续借提醒")
        self.assertTrue(result["over_budget"])
        self.assertEqual(len(result["read"]), 2)
        with self.assertRaises(ValueError):
            guide.check()

    def test_wrong_expectation(self):
        self.data["cases"][0]["ids"] = []
        with self.assertRaises(ValueError):
            self.load().check()


if __name__ == "__main__":
    unittest.main()
