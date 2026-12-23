"""Runs the deploy against a small server that answers like Roblox."""

import base64
import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent / "deploy"))

import deploy  # noqa: E402

MODEL = b"<roblox!\x89\xff\r\n\x00 data"
WAITING = (200, {"path": "tasks/1", "state": "PROCESSING"})
TEST = {"UNIVERSE_TEST_ID": "1", "PLACE_TEST_ID": "2, 3", "PLACE_TEST_GLOBAL_ID": "9"}


def done(result):
    return 200, {"path": "tasks/1", "state": "COMPLETE", "output": {"results": [result]}}


class DeployTest(unittest.TestCase):
    def setUp(self):
        self.seen = []
        self.answers = []
        test = self

        class Roblox(BaseHTTPRequestHandler):
            def answer(self):
                body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                test.seen.append((self.command, self.path, self.headers["x-api-key"], body))
                status, reply = test.answers.pop(0)
                self.send_response(status)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            do_GET = do_POST = answer

            def log_message(self, *arguments):
                pass

        server = HTTPServer(("127.0.0.1", 0), Roblox)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.model = folder / "Agents.rbxm"
        self.model.write_bytes(MODEL)
        self.universes = folder / "universe"
        self.universes.mkdir()
        for name, value in (
            ("API", f"http://127.0.0.1:{server.server_port}"),
            ("UNIVERSES", str(self.universes)),
            ("POLL_SECONDS", 0),
            ("POLLS", 3),
            ("RETRY_SECONDS", 0),
            ("RETRIES", 3),
        ):
            self.enterContext(mock.patch.object(deploy, name, value))

    def deploy(self, *answers, kind="test", environment=TEST, key="secret"):
        self.answers = list(answers)
        printed = io.StringIO()
        with mock.patch.dict(os.environ, {"ROBLOX_API_KEY": key, **environment}, clear=True):
            with contextlib.redirect_stdout(printed):
                try:
                    deploy.main(self.model, "0.3.0 abc1234", kind)
                finally:
                    self.printed = printed.getvalue()

    def paths(self, method="POST"):
        return [path for seen, path, _, _ in self.seen if seen == method]

    def test_sends_the_package_to_every_test_place(self):
        self.deploy(WAITING, WAITING, done("saved"), done("saved"), done("saved"))
        places = "/universes/1/places/{}/luau-execution-session-tasks"
        self.assertEqual(self.paths(), [places.format(place) for place in (2, 3, 9)])
        self.assertEqual(self.paths("GET"), ["/tasks/1"] * 2)
        self.assertEqual({key for _, _, key, _ in self.seen}, {"secret"})
        script = json.loads(self.seen[0][3])["script"]
        self.assertIn('local PACKAGE = "Agents"\nlocal BUILD = "0.3.0 abc1234"\n', script)
        self.assertIn(base64.b64encode(MODEL).decode(), script)
        self.assertIn("SavePlaceAsync", script)
        self.assertIn("Agents 0.3.0 abc1234 is in test, place 9.", self.printed)

    def test_sends_a_release_to_the_universes(self):
        (self.universes / "arena.json").write_text('{"universe-id": "5", "place-id": ["6", "7"]}')
        (self.universes / "copy.json").write_text('{"universe-id": "5", "place-id": ["7"]}')
        (self.universes / "example.json").write_text('{"universe-id": "", "place-id": []}')
        self.deploy(done("saved"), done("saved"), kind="release")
        self.assertEqual([path.split("/")[2:5] for path in self.paths()], [["5", "places", "6"], ["5", "places", "7"]])

    def test_sends_a_release_to_a_game_after_its_test_universe(self):
        (self.universes / "arena.json").write_text('{"universe-id": "5", "place-id": ["6"]}')
        (self.universes / "arena-test.json").write_text('{"universe-id": "7", "place-id": ["8"]}')
        for kind, place in (("release", "8"), ("games", "6")):
            with self.subTest(kind):
                self.seen.clear()
                self.deploy(done("saved"), kind=kind)
                self.assertEqual([path.split("/")[4] for path in self.paths()], [place])

    def test_changes_nothing_without_ids(self):
        for kind, environment in (("release", TEST), ("games", TEST), ("test", {}), ("test", {"UNIVERSE_TEST_ID": "1"})):
            with self.subTest(kind=kind, environment=environment):
                self.deploy(kind=kind, environment=environment, key="")
                self.assertIn("::notice::", self.printed)
        self.assertEqual(self.seen, [])

    def test_loads_the_place_again_after_another_package_saved_it(self):
        self.deploy(done("stale"), done("saved"), environment={"UNIVERSE_TEST_ID": "1", "PLACE_TEST_ID": "2"})
        self.assertEqual(len(self.paths()), 2)

    def test_waits_for_a_busy_server(self):
        one = {"UNIVERSE_TEST_ID": "1", "PLACE_TEST_ID": "2"}
        self.deploy((429, {}), (503, {}), WAITING, done("saved"), environment=one)
        self.assertEqual(len(self.paths()), 3)

    def test_goes_on_after_a_place_that_failed(self):
        failed = (200, {"path": "tasks/1", "state": "FAILED", "error": {"message": "not allowed"}})
        with self.assertRaisesRegex(deploy.DeployError, "not in every place"):
            self.deploy((403, {"message": "no permission"}), failed, done("saved"))
        for text in ("place 2: Roblox answered HTTP 403", "luau-execution-sessions", "place 3: not allowed", "over 8 MB"):
            self.assertIn(text, self.printed)
        self.assertIn("is in test, place 9.", self.printed)

    def test_needs_a_key(self):
        with self.assertRaisesRegex(deploy.DeployError, "ROBLOX_API_KEY"):
            self.deploy(key=" ")
        self.assertEqual(self.seen, [])


if __name__ == "__main__":
    unittest.main()
