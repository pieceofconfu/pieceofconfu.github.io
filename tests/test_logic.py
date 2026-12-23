"""Unit and data-contract tests for src/data.js and src/logic.js via headless Chrome."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re
import subprocess
import tempfile
import threading
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
CHROME_PATHS = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
)

HARNESS_HTML = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Logic Test Harness</title></head>
<body>
<pre id="results"></pre>
<script src="/src/data.js"></script>
<script src="/src/logic.js"></script>
<script>
(function () {
  const out = { errors: [], data: null, checks: {} };
  try {
    const D = window.PORTFOLIO_DATA;
    const L = window.PORTFOLIO_LOGIC;
    out.data = {
      hasData: Boolean(D),
      hasLogic: Boolean(L),
      profile: D ? D.profile : null,
      archIds: D ? D.architectureNodes.map((n) => n.id) : [],
      archBlob: D ? JSON.stringify(D.architectureNodes) : "",
      ctrlIds: D ? D.controllers.map((c) => c.id) : [],
      ctrlBlob: D ? JSON.stringify(D.controllers) : "",
      projectUrls: D ? D.projects.map((p) => p.url) : [],
      pubCount: D ? D.publications.length : 0,
      pubBlob: D ? JSON.stringify(D.publications) : "",
      galleryCount: D ? D.gallery.length : 0,
    };
    if (D && L) {
      out.checks = {
        archCan: L.getArchitectureNode(D.architectureNodes, "can"),
        archMissing: L.getArchitectureNode(D.architectureNodes, "unknown"),
        archEmpty: L.getArchitectureNode(D.architectureNodes, ""),
        archNullList: L.getArchitectureNode(null, "can"),
        ctrlKalman: L.getControllerSpec(D.controllers, "kalman"),
        ctrlMissing: L.getControllerSpec(D.controllers, "nonexistent"),
        ctrlNull: L.getControllerSpec(D.controllers, null),
        galleryWrapFwd: L.getNextGalleryIndex(4, 1, 5),
        galleryWrapBack: L.getNextGalleryIndex(0, -1, 5),
        galleryInvalidTotal: L.getNextGalleryIndex(0, 1, 0),
        galleryNegTotal: L.getNextGalleryIndex(2, 1, -3),
        copyOk: L.formatCopyStatus(true, "erimonay.99@gmail.com"),
        copyFail: L.formatCopyStatus(false, "erimonay.99@gmail.com"),
        copyEmpty: L.formatCopyStatus(true, ""),
      };
    }
  } catch (err) {
    out.errors.push(String(err));
  }
  document.getElementById("results").textContent = JSON.stringify(out);
})();
</script>
</body>
</html>
"""


def find_browser() -> Path:
    for candidate in CHROME_PATHS:
        if candidate.is_file():
            return candidate
    raise RuntimeError("No Chromium-based browser found for JS tests")


def run_harness() -> dict:
    class HarnessHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(REPO_ROOT), **kwargs)

        def do_GET(self):
            if self.path == "/__harness__.html":
                body = HARNESS_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            super().do_GET()

        def log_message(self, format, *args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), HarnessHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        browser = find_browser()
        with tempfile.TemporaryDirectory(prefix="portfolio-logic-") as profile_dir:
            cmd = [
                str(browser),
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--user-data-dir={profile_dir}",
                "--virtual-time-budget=3000",
                "--dump-dom",
                f"http://127.0.0.1:{port}/__harness__.html",
            ]
            proc = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30, check=False
            )
    finally:
        server.shutdown()
        server.server_close()

    match = re.search(r'<pre id="results">(.*?)</pre>', proc.stdout, re.S)
    if not match:
        raise AssertionError(f"Harness produced no results. stderr={proc.stderr}")
    raw = (
        match.group(1)
        .replace("&quot;", '"')
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
    )
    return json.loads(raw)


class TestPortfolioDataAndLogic(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = run_harness()

    def test_modules_load_without_runtime_errors(self) -> None:
        self.assertEqual(self.result["errors"], [])
        self.assertTrue(self.result["data"]["hasData"], "PORTFOLIO_DATA missing")
        self.assertTrue(self.result["data"]["hasLogic"], "PORTFOLIO_LOGIC missing")

    def test_verified_architecture_and_controller_constants(self) -> None:
        data = self.result["data"]
        self.assertEqual(data["archIds"], ["vision", "control", "ros", "can", "turret"])
        for token in ("1600 steps / 360", "57600", "125 kbps", "0x123", "0x122", "0x124", "D8", "D9", "D10"):
            self.assertIn(token, data["archBlob"], f"Missing architecture spec token: {token}")

        self.assertEqual(data["ctrlIds"], ["direct", "pd", "kalman"])
        for token in ("0.1875", "0.375", "0.001", "0.04", "1.65", "0.20"):
            self.assertIn(token, data["ctrlBlob"], f"Missing controller spec token: {token}")

    def test_verified_projects_and_publications(self) -> None:
        data = self.result["data"]
        expected_repos = [
            "https://github.com/pieceofconfu/dart26",
            "https://github.com/pieceofconfu/firsatradari",
            "https://github.com/pieceofconfu/ModuraAR",
            "https://github.com/pieceofconfu/agent-office",
            "https://github.com/pieceofconfu/new_simu_rosnoetic",
            "https://github.com/pieceofconfu/koc_med_universty_windy_archery_challenge",
        ]
        self.assertEqual(data["projectUrls"], expected_repos)
        self.assertEqual(data["pubCount"], 2)
        for author in ("Erim Onay", "Süleyman Başağaç", "Merve Seda Tang", "İnci Umakoğlu", "Hamdi Melih Saraoğlu"):
            self.assertIn(author, data["pubBlob"], f"Missing co-author: {author}")
        self.assertEqual(data["profile"]["email"], "erimonay.99@gmail.com")

    def test_pure_logic_happy_paths_and_guard_clauses(self) -> None:
        checks = self.result["checks"]
        self.assertEqual(checks["archCan"]["id"], "can")
        self.assertIsNone(checks["archMissing"])
        self.assertIsNone(checks["archEmpty"])
        self.assertIsNone(checks["archNullList"])

        self.assertEqual(checks["ctrlKalman"]["id"], "kalman")
        self.assertIsNone(checks["ctrlMissing"])
        self.assertIsNone(checks["ctrlNull"])

        self.assertEqual(checks["galleryWrapFwd"], 0)
        self.assertEqual(checks["galleryWrapBack"], 4)
        self.assertEqual(checks["galleryInvalidTotal"], -1)
        self.assertEqual(checks["galleryNegTotal"], -1)

        self.assertIn("erimonay.99@gmail.com", checks["copyOk"])
        self.assertIn("erimonay.99@gmail.com", checks["copyFail"])
        self.assertEqual(checks["copyEmpty"], "")


if __name__ == "__main__":
    unittest.main()
