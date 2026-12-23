"""Runs the upload against a small server that answers like Roblox."""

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

sys.path.insert(0, str(Path(__file__).parent.parent / "upload"))

import upload  # noqa: E402

MODEL = b"<roblox!\x89\xff\r\n\x00 data"
WAITING = (200, {"path": "operations/1"})
DONE = {"path": "operations/1", "done": True, "response": {"assetId": "42", "revisionId": "2"}}
REFUSED = {"path": "operations/1", "done": True, "error": {"message": "bad file"}}


class UploadTest(unittest.TestCase):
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

            do_GET = do_POST = do_PATCH = answer

            def log_message(self, *arguments):
                pass

        server = HTTPServer(("127.0.0.1", 0), Roblox)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name, value in (("API", f"http://127.0.0.1:{server.server_port}"), ("POLL_SECONDS", 0), ("POLLS", 3)):
            self.enterContext(mock.patch.object(upload, name, value))

    def upload(self, asset, *answers, key="secret", group="7"):
        self.answers = list(answers)
        package = {"version": "1.2.3", "description": "Who is a member", "roblox": asset}
        (self.folder / "package.json").write_text(json.dumps(package))
        (self.folder / "Membership.rbxm").write_bytes(MODEL)
        environment = {"ROBLOX_API_KEY": key, "ROBLOX_GROUP_ID": group, "GITHUB_OUTPUT": str(self.folder / "output")}
        printed = io.StringIO()
        with mock.patch.dict(os.environ, environment, clear=True), contextlib.redirect_stdout(printed):
            upload.main(self.folder / "package.json", self.folder / "Membership.rbxm")
        return printed.getvalue()

    def test_creates_a_package_for_the_group(self):
        printed = self.upload({}, WAITING, WAITING, (200, DONE))
        method, path, key, body = self.seen[0]
        self.assertEqual((method, path, key), ("POST", "/assets", "secret"))
        self.assertIn(b'"creator": {"groupId": "7"}', body)
        self.assertIn(b'"displayName": "Membership"', body)
        self.assertIn(b"\r\n\r\n" + MODEL + b"\r\n--", body)
        self.assertEqual([seen[:2] for seen in self.seen[1:]], [("GET", "/operations/1")] * 2)
        self.assertIn('"assetId": "42"', printed)
        self.assertEqual((self.folder / "output").read_text(), "asset-id=42\n")

    def test_adds_a_version_to_the_package(self):
        printed = self.upload({"assetId": "42"}, (200, DONE))
        self.assertEqual(self.seen[0][:2], ("PATCH", "/assets/42"))
        self.assertNotIn("before the next version", printed)

    def test_reads_the_state_again_after_an_error(self):
        self.upload({"assetId": "42"}, (200, {"operationId": "1"}), (500, {}), (200, DONE))
        self.assertEqual(len(self.seen), 3)

    def test_stops_with_the_reason(self):
        for group, answers, reason in (
            ("", [], "ROBLOX_GROUP_ID"),
            ("my group", [], "ROBLOX_GROUP_ID"),
            ("7", [(403, {"message": "no permission"})], "403.*no permission"),
            ("7", [(200, REFUSED)], "bad file"),
            ("7", [WAITING] * 4, "did not finish"),
        ):
            with self.subTest(reason), self.assertRaisesRegex(upload.UploadError, reason):
                self.upload({}, *answers, group=group)

    def test_needs_a_key(self):
        with self.assertRaisesRegex(upload.UploadError, "ROBLOX_API_KEY"):
            self.upload({}, key=" ")
        self.assertEqual(self.seen, [])


if __name__ == "__main__":
    unittest.main()
