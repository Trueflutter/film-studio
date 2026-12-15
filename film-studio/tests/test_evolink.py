from pathlib import Path
from unittest.mock import patch
import tempfile
import json
import sys
import unittest
import os

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from filmkit import gen, core


class EvoLink(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / 'production.json').write_text('{"aspect":"9:16","budget_usd":1,"slug":"demo"}')
        self.prod = core.Production(root)
        self.prod.dir('shots').mkdir()
        self.prompt = root / "prompt.txt"
        self.prompt.write_text("Dad hides a smile.")
        self.opts = dict(prod=self.prod, shot="S01", via="evolink", prompt_file=str(self.prompt),
                         model="happywan-1.0-text-to-video", images=[], duration=6, res="720p")

    def run_gen(self, **kw):
        return gen.generate(**(self.opts | kw))

    def test_preflight(self):
        with patch.object(gen, "_http") as http, patch.object(gen, "_upload") as upload:
            for args in [dict(via="ark"), dict(via="fal"), dict(res="4k"), dict(duration=46),
                         dict(count=2), dict(count=-1), dict(shot="../x"), dict(params=["duration=3"]),
                         dict(params=["n=10"]), dict(params=["model=other"]), dict(model="unknown"),
                         dict(images=[str(self.prompt)]), dict(cost="-2"), dict(draft=True)]:
                with self.subTest(args=args), self.assertRaises(core.FilmError):
                    self.run_gen(**args)
            with patch.dict(os.environ, EVOLINK_BASE_URL="https://example.invalid"):
                with self.assertRaises(core.FilmError):
                    self.run_gen()
            self.run_gen(dry_run=True)
            http.assert_not_called()
            upload.assert_not_called()

    def test_reference_roles(self):
        img, sound = "https://example.org/one.png", "https://example.org/voice.mp3"
        def payload(route, **opts):
            return gen.build_payload("evolink", "happywan-1.0-"+route, "test", [img], "", 6,
                                     "720p", "9:16", True, "", False, None, {}, **opts)[1]
        self.assertEqual(payload("image-to-video")["image_start"], img)
        self.assertEqual(payload("reference-video", audio_refs=[sound])["audio_urls"], [sound])
        with self.assertRaises(core.FilmError):
            payload("image-to-video", audio_refs=[sound])

    @patch.dict(os.environ, EVOLINK_API_KEY="test-only")
    def test_recovery(self):
        with patch.object(gen, "_http", return_value={"id":"test123"}) as http, patch.object(
                gen, "_wait", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                self.run_gen()
            with self.assertRaises(core.FilmError):
                self.run_gen()
            self.assertEqual(http.call_count, 1)
        rec = gen._pending(self.prod)[0]
        rec["poll"] = "https://example.invalid"
        result = {"status":"completed", "results":["https://example.org/out.png?secret=signature"]}
        with patch.object(gen, "_http", return_value=result) as http:
            gen._wait(rec, {})
            self.assertEqual(http.call_args.args[1],"https://api.evolink.ai/v1/tasks/test123")
        with patch.object(gen, "_download", side_effect=lambda u,p:p.write_bytes(b"fake")):
            gen._finish(self.prod, rec, result)
            gen._finish(self.prod, rec, result)
        self.assertEqual(len(self.prod.takes()), 1)
        self.assertNotIn("signature", self.prod.takes_path.read_text())
        self.assertFalse(gen._pending(self.prod))

    @patch.dict(os.environ, EVOLINK_API_KEY="test-only")
    def test_lock_and_recovery_boundaries(self):
        with core.production_lock(self.prod), patch.object(gen, "_http") as http:
            with self.assertRaises(core.FilmError):
                self.run_gen()
            http.assert_not_called()
        with patch.object(gen, "_http", side_effect=ConnectionError) as http:
            with self.assertRaises(ConnectionError):
                self.run_gen()
            gen.jobs(self.prod, resume=True)
            self.assertEqual(http.call_count, 1)
            self.assertGreater(gen.committed(self.prod), .56)
        for vendor, task in [("ark", "abc"), ("evolink", "../unsafe")]:
            with self.assertRaises(core.FilmError):
                gen._wait({"via":vendor, "job":task}, {})
        with self.assertRaises(core.FilmError):
            gen.NoRedirect().redirect_request(None)

    def test_manual_reference_redaction(self):
        from filmkit.log import add_take
        add_take(self.prod, "S01", str(self.prompt), refs="https://example.org/clip?secret=signed")
        self.assertNotIn("signed", self.prod.takes_path.read_text())
