"""Standard library checks. Network and paid requests are replaced with local fixtures."""
from contextlib import redirect_stdout, chdir
import io
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT/"examples/jobs.py"


class Explorer(unittest.TestCase):
    def test_build(self):
        for path, expected in runpy.run_path(str(ROOT/"build.py"))["generate"]().items():
            self.assertEqual((ROOT/path).read_text(), expected)
        html = (ROOT/"index.html").read_text()
        self.assertIn("https://apify.com/benthepythondev/remoteok-jobs-scraper", html)
        self.assertIn("default-src 'none'", html)
        self.assertNotIn("<script src=", html)
        meta = html.split('<script type="application/ld+json">')[1].split('</script>')[0]
        self.assertEqual(json.loads(meta)["@type"], "SoftwareApplication")

    def test_rows(self):
        schema = json.loads((ROOT/"schema/row.json").read_text())
        rows = json.loads((ROOT/"examples/jobs.json").read_text())
        self.assertEqual(len(schema["required"]), 15)
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertEqual(set(row), set(schema["required"]))
        self.assertIsNone(rows[1]["currency"])
        self.assertGreater(rows[1]["salary_min"], 0)

    def test_dry(self):
        with patch.object(sys, "argv", ["jobs.py"]), patch("urllib.request.urlopen") as mock, redirect_stdout(io.StringIO()) as out:
            runpy.run_path(str(SCRIPT),run_name="__main__")
            mock.assert_not_called()
            self.assertEqual(json.loads(out.getvalue())["input"], json.loads((ROOT/"examples/input.json").read_text()))

    def test_live_requires_token(self):
        with patch.dict(os.environ,{},clear=True), patch.object(sys, "argv", ["jobs.py","--run"]), patch("urllib.request.urlopen") as mock:
            with self.assertRaisesRegex(SystemExit,"APIFY_TOKEN"):
                runpy.run_path(str(SCRIPT), run_name="__main__")
            mock.assert_not_called()

    def test_success_only_once(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp), patch.object(sys, "argv", ["jobs.py","--run"]), \
                patch.dict(os.environ, {"APIFY_TOKEN":"test-only"}), patch("urllib.request.urlopen") as mock:
            marker = Path(".remoteok-first-result.json")
            for n in (0, 1, 2):
                response = [{"job_id":str(i)} for i in range(n)]
                mock.return_value = io.BytesIO(json.dumps(response).encode())
                with redirect_stdout(io.StringIO()) as out:
                    runpy.run_path(str(SCRIPT),run_name="__main__")
                self.assertEqual(json.loads(out.getvalue()),response)
                req = mock.call_args.args[0]
                self.assertEqual(req.get_header("Authorization"),"Bearer test-only")
                self.assertNotIn("test-only",req.full_url)
                self.assertTrue(req.full_url.endswith("maxTotalChargeUsd=0.01505"))
                self.assertEqual(json.loads(req.data)["keyword"],"python")
                self.assertEqual(marker.exists(), n>0)
            self.assertEqual(json.loads(marker.read_text()),{"event":"first_nonempty_api_response","count":1})
