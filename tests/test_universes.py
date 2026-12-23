"""Reads universe files, good and bad."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "deploy"))

import universes  # noqa: E402


class UniversesTest(unittest.TestCase):
    def test_skips_empty_ids(self):
        for text, expected in (
            ('{"universe-id": "1", "place-id": ["2", "", " 3 "]}', ("1", ["2", "3"])),
            ('{"universe-id": 1, "place-id": [2]}', ("1", ["2"])),
            ('{"universe-id": "", "place-id": ["", ""]}', ("", [])),
        ):
            with self.subTest(text):
                self.assertEqual(universes.parse(text), expected)

    def test_stops_with_the_reason(self):
        for text, reason in (
            ('{"universe-id": "1", "place-id": ["2",]}', "not valid JSON"),
            ('{"universe-id": "1", "place-id": "2"}', "list of ids"),
            ('{"universe-id": "1", "places": []}', "exactly"),
            ("[]", "exactly"),
            ('{"universe-id": "my game", "place-id": []}', "only digits"),
            ('{"universe-id": "1", "place-id": ["1/2"]}', "only digits"),
        ):
            with self.subTest(text), self.assertRaisesRegex(universes.UniverseError, reason):
                universes.parse(text)

    def test_names_each_universe_after_its_file(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.assertEqual(universes.read(folder / "missing"), [])
        (folder / "zoo.json").write_text('{"universe-id": "1", "place-id": ["2"]}')
        (folder / "arena.json").write_text('{"universe-id": "", "place-id": []}')
        self.assertEqual(universes.read(folder), [("arena", "", []), ("zoo", "1", ["2"])])
        (folder / "bad.json").write_text("{")
        with self.assertRaisesRegex(universes.UniverseError, "bad.json"):
            universes.read(folder)


    def test_a_test_universe_holds_the_game_back(self):
        found = [(name, "1", ["2"]) for name in ("arena", "zoo", "zoo-test")]
        self.assertEqual([name for name, _, _ in universes.for_release(found)], ["arena", "zoo-test"])
        self.assertEqual([name for name, _, _ in universes.for_games(found)], ["arena", "zoo"])

    def test_a_test_universe_without_ids_holds_the_game_back_too(self):
        found = [("zoo", "1", ["2"]), ("zoo-test", "", [])]
        self.assertEqual(universes.for_release(found), [("zoo-test", "", [])])


if __name__ == "__main__":
    unittest.main()
