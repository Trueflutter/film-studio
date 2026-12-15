from pathlib import Path
from unittest.mock import patch
import tempfile
import io
import json
import urllib.request
import urllib.response
from email.message import Message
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

    @patch.dict(os.environ, EVOLINK_API_KEY="offline")
    @patch.object(gen, "load_env", return_value=None)
    def test_preflight(self, _env):
        with patch.object(gen, "_http") as http, patch.object(gen, "_upload") as upload:
            with self.assertRaisesRegex(core.FilmError, "Batch exceeds"):
                self.run_gen(count=2)
            with self.assertRaisesRegex(core.FilmError, "Missing cost"):
                self.run_gen(model="unknown-seedance-2.5-premium", duration=3)
            self.assertIsNone(gen.rate_for("evolink", "unknown-seedance-2.5-premium", "720p"))
            img = self.prod.root / "img.png"
            img.write_bytes(b"fixture")
            folder = self.prod.root / "folder.png"
            folder.mkdir()
            for args in [dict(model="gemini-nano-banana-3", images=[str(img)], cost=".1"),
                         dict(model="gemini-3-pro-image", images=[str(img)], cost=".1"),
                         dict(kind="image", duration=None, res="", cost="0.1"),
                         dict(model="happywan-1.0-image-to-video", images=[str(img), str(folder)]),
                         dict(model=gen.OMNI+"text-to-video", images=[str(img)]),
                         dict(model=gen.OMNI+"text-to-video", duration=1),
                         dict(model=gen.OMNI+"video-extend", cost=".5"),
                         dict(model="kling-v4-image-to-video", cost=".99"),
                         dict(via="ark"), dict(via="fal"), dict(res="4k"), dict(duration=46),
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
        video = "https://example.org/one.mp4"
        end = "https://example.org/two.png"
        for route, images, role, voices, clips, fields in [
            ("text-to-video", [], "", [], [], {}),
            ("image-to-video", [img], "", [], [], {"image_start":img}),
            ("image-to-video", [img,end], "", [], [], {"image_start":img,"image_end":end}),
            ("image-to-video", [end], "last_frame", [], [], {"image_end":end}),
            ("reference-video", [img], "", [sound], [video],
             {"audio_urls":[sound], "video_urls":[video], "image_urls":[img]})
        ]:
            model = "happywan-1.0-" + route
            payload = gen.build_payload("evolink", model, "test", images, role, 6, "720p", "9:16",
                                        True, "", False, None, {}, audio_refs=voices, video_refs=clips)
            aspect = "adaptive" if route == "image-to-video" else "9:16"
            self.assertEqual(payload, ("https://api.evolink.ai/v1/videos/generations",
                {"model":model, "prompt":"test", "duration":6, "quality":"720p",
                 "aspect_ratio":aspect, "generate_audio":True, **fields}))
        with self.assertRaises(core.FilmError):
            gen.build_payload("evolink", "happywan-1.0-image-to-video", "test", [img], "", 6,
                              "720p", "9:16", True, "", False, None, {}, audio_refs=[sound])

    def test_take_cannot_escape_production(self):
        with tempfile.TemporaryDirectory() as outside:
            other = Path(outside) / "outside.png"
            other.write_bytes(b"private")
            self.prod.save_takes([dict(take="S01_t001", file=str(other))])
            with patch.object(gen, "_upload") as upload, patch.object(gen, "_http") as http:
                with self.assertRaisesRegex(core.FilmError, "outside production"):
                    self.run_gen(model="happywan-1.0-image-to-video", images=["S01_t001"])
                upload.assert_not_called()
                http.assert_not_called()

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
        gen._save_pending(self.prod, [rec])
        with patch.object(gen, "_http", return_value=result) as poll, patch.object(
                gen, "_download", side_effect=lambda u,p:p.write_bytes(b"fake")) as download:
            with patch.object(gen, "_save_pending", side_effect=OSError), self.assertRaises(core.FilmError):
                gen.jobs(self.prod, resume=True)
            self.assertEqual(gen.committed(self.prod), .57)
            self.assertEqual(len(gen._pending(self.prod)), 1)
            gen.jobs(self.prod, resume=True)
            self.assertEqual(poll.call_count, 1)
            self.assertEqual(poll.call_args.args[:2], ("GET", "https://api.evolink.ai/v1/tasks/test123"))
            self.assertEqual(download.call_count, 1)
        self.assertEqual(gen.committed(self.prod), .57)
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

    @patch.dict(os.environ, EVOLINK_API_KEY="offline")
    def test_failure_does_not_block_collection(self):
        records = [dict(job=job, shot="S01", via="evolink", model="test", stage="draft", res="",
                        mode="", prompt="", refs="", notes="", cost=.1) for job in ("bad","empty","invalid","good")]
        gen._save_pending(self.prod, records)
        replies = [{"status":"failed"}, {"status":"completed", "results":[],
                    "input":{"image_urls":["https://example.org/source.png"]}},
                   None, {"status":"completed", "results":["https://example.org/out.png"]}]
        with patch.object(gen, "_http", side_effect=replies), patch.object(
                gen, "_download", side_effect=lambda u,p:p.write_bytes(b"media")) as download:
            with self.assertRaisesRegex(core.FilmError,"3 job"):
                gen.jobs(self.prod, resume=True)
            self.assertEqual(download.call_count, 1)
            self.assertEqual(download.call_args.args[0], "https://example.org/out.png")
        self.assertEqual([r["job"] for r in gen._pending(self.prod)], ["bad", "empty", "invalid"])
        self.assertEqual([r["job"] for r in self.prod.takes()], ["good"])

    def test_cli_redaction(self):
        from filmkit import cli
        with patch.object(cli, "find_production", return_value=self.prod) as find, patch.object(
                gen, "_download", side_effect=lambda u,p:p.write_bytes(b"media")):
            self.assertEqual(cli.main(["take","add","S01","https://example.org/private/face.png?key=signed"]), 0)
            find.assert_called_once()
        self.assertNotRegex(self.prod.takes_path.read_text(), "example.org|private|signed")
        with patch("sys.stdout", new_callable=io.StringIO) as stdout:
            self.run_gen(dry_run=True, model="happywan-1.0-image-to-video",
                         images=["https://example.org/opaque-token"])
            self.assertNotIn("opaque-token", stdout.getvalue())

    def test_manual_reference_redaction(self):
        from filmkit.log import add_take
        add_take(self.prod, "S01", str(self.prompt), refs="https://example.org/clip?secret=signed")
        self.assertNotIn("signed", self.prod.takes_path.read_text())

    def test_input_links(self):
        with tempfile.TemporaryDirectory() as outside, patch.object(gen, "_http") as http, patch.object(
                gen, "_upload") as upload:
            secret = Path(outside) / "other.txt"
            secret.write_text("private")
            img, prompt = self.prod.root / "img.png", self.prod.root / "readme.md"
            img.symlink_to(secret)
            prompt.symlink_to(secret)
            for opts in (dict(prompt_file=str(prompt)), dict(images=[str(img)], model="happywan-1.0-image-to-video")):
                with self.assertRaisesRegex(core.FilmError, "outside production"):
                    self.run_gen(**opts, dry_run=True)
            disguise = self.prod.root / "disguised.png"
            disguise.symlink_to(self.prompt)
            with self.assertRaisesRegex(core.FilmError, "readable image"):
                self.run_gen(images=[str(disguise)], model="happywan-1.0-image-to-video", dry_run=True)
            http.assert_not_called()
            upload.assert_not_called()

    def test_transport_redirect(self):
        origin = "https://api.evolink.ai/v1/videos/generations"
        headers = Message()
        headers["Location"] = "https://elsewhere.invalid/"
        redirect = urllib.response.addinfourl(io.BytesIO(), headers, origin, 302)
        redirect.msg = "Found"
        with patch.object(urllib.request.HTTPSHandler, "https_open", return_value=redirect) as transport:
            with self.assertRaisesRegex(core.FilmError, "Unexpected redirect"):
                gen._http("POST", origin, {"Authorization":"Bearer offline"}, {})
            self.assertEqual(transport.call_count, 1)

    @patch.dict(os.environ, EVOLINK_API_KEY="offline")
    def test_board_revision_cannot_reuse_previous_upload_name(self):
        frame = self.prod.root / "panel-8.jpg"
        with tempfile.TemporaryDirectory() as home, patch.object(Path, "home", return_value=Path(home)), patch.object(
                gen, "_http", side_effect=[{"data": {"file_url": "https://example.org/old"}},
                                           {"data": {"file_url": "https://example.org/new"}}]) as http:
            frame.write_bytes(b"old board")
            old = gen._upload(self.prod, frame)
            frame.write_bytes(b"new board")
            new = gen._upload(self.prod, frame)
            self.assertNotEqual(old, new)
            self.assertEqual(gen._upload(self.prod, frame), new)
            first, second = (call.args[3]["file_name"] for call in http.call_args_list)
            self.assertNotEqual(first, second)
            self.assertTrue(second.endswith(".jpg"))
            self.assertNotIn("panel-8", second)

    @patch.dict(os.environ, EVOLINK_API_KEY="offline")
    def test_paid_path_with_local_frame_offline(self):
        image = self.prod.root / "frame.png"
        image.write_bytes(b"fixture")
        upload_url = "https://example.org/private-upload"
        result = {"id":"local123","results":["https://example.org/result.png?private-result"]}
        with tempfile.TemporaryDirectory() as home, patch.object(Path, "home", return_value=Path(home)), patch.object(
                gen, "_http", side_effect=[{"data":{"file_url":upload_url}}, result]) as http, patch.object(
                gen, "_download", side_effect=lambda u,p:p.write_bytes(b"fixture")):
            self.run_gen(images=[str(image)], model="happywan-1.0-image-to-video", audio=True, cost=".57")
            upload, create = http.call_args_list
            self.assertEqual(upload.args[:2], ("POST", "https://files-api.evolink.ai/api/v1/files/upload/base64"))
            self.assertEqual(upload.args[3]["base64_data"], "data:image/png;base64,Zml4dHVyZQ==")
            self.assertEqual(create.args[:2], ("POST","https://api.evolink.ai/v1/videos/generations"))
            self.assertEqual(create.args[3]["image_start"], upload_url)
            cache, = Path(home).rglob("uploads.json")
            self.assertEqual(next(iter(json.loads(cache.read_text()).values()))["url"], upload_url)
            if os.name == "posix":
                self.assertEqual(cache.stat().st_mode & 0o077, 0)
            self.assertFalse(list(self.prod.root.rglob("*uploads.json")))
            self.assertNotIn("private-", self.prod.takes_path.read_text())
            self.assertFalse(gen._pending(self.prod))
