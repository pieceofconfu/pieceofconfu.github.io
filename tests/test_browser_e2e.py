"""Headless Chrome end-to-end rendering, layout overflow, interaction, and screenshot checks."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re
import subprocess
import tempfile
import threading
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SHOTS_DIR = REPO_ROOT / "tests" / "shots"
CHROME_PATHS = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
)

E2E_PROBE_SCRIPT = """
<pre id="e2e-results" style="display:none"></pre>
<script>
(function () {
  const errors = [];
  window.addEventListener("error", (e) => errors.push(String(e.message || e.error)));
  window.addEventListener("unhandledrejection", (e) => errors.push(String(e.reason)));

  async function runProbe() {
    // Force all lazy images to load eagerly for verification
    document.querySelectorAll("img[loading='lazy']").forEach((img) => {
      img.setAttribute("loading", "eager");
    });

    await new Promise((r) => setTimeout(r, 350));

    const imgs = Array.from(document.querySelectorAll("main img")).map((img) => ({
      src: img.getAttribute("src"),
      complete: img.complete,
      naturalWidth: img.naturalWidth,
      naturalHeight: img.naturalHeight,
    }));

    const overflow = {
      scrollWidth: document.documentElement.scrollWidth,
      bodyScrollWidth: document.body.scrollWidth,
      innerWidth: window.innerWidth,
      hasOverflow:
        document.documentElement.scrollWidth > window.innerWidth ||
        document.body.scrollWidth > window.innerWidth,
    };

    // Test Certificate modal open, PDF links, and close
    const certTrigger = document.querySelector('[data-cert-open="yolov8"]');
    const certModal = document.querySelector('[data-cert-modal]');
    let certModalOpen = false;
    let certModalHasPdfs = false;
    let certModalClosed = false;
    if (certTrigger && certModal) {
      certTrigger.click();
      certModalOpen = Boolean(certModal.open);
      const pLink = certModal.querySelector('[data-cert-paper-link]');
      const cLink = certModal.querySelector('[data-cert-pdf-link]');
      certModalHasPdfs = Boolean(
        pLink && pLink.getAttribute('href').includes('paper-yolov8-tracking.pdf') &&
        cLink && cLink.getAttribute('href').includes('cert-yolov8-tracking.pdf')
      );
      const closeBtn = certModal.querySelector('[data-cert-close]');
      if (closeBtn) closeBtn.click();
      certModalClosed = !certModal.open;
    }

    // Test Mobile Nav toggle
    const navToggle = document.querySelector('.nav__toggle');
    let navToggledOpen = false;
    if (navToggle) {
      navToggle.click();
      navToggledOpen = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.click();
    }

    const payload = {
      errors,
      overflow,
      imgs,
      certModalOpen,
      certModalHasPdfs,
      certModalClosed,
      navToggledOpen,
    };
    document.getElementById("e2e-results").textContent = JSON.stringify(payload);
  }

  window.addEventListener("load", () => {
    setTimeout(runProbe, 150);
  });
})();
</script>
"""


def find_browser() -> Path:
    for candidate in CHROME_PATHS:
        if candidate.is_file():
            return candidate
    raise RuntimeError("No Chromium browser installed")


class PortfolioServer:
    def __init__(self) -> None:
        self.server = None
        self.port = 0

    def __enter__(self):
        class Handler(SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(REPO_ROOT), **kwargs)

            def do_GET(self):
                if self.path == "/__e2e__.html":
                    html = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
                    # Strip Google Fonts in offline sandbox test so headless chrome never stalls on external CSS
                    html = re.sub(r'<link[^>]+fonts\.google[^>]+>', '', html)
                    injected = html.replace("</body>", E2E_PROBE_SCRIPT + "\n</body>")
                    body = injected.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                if self.path == "/__shot__.html":
                    html = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
                    html = re.sub(r'<link[^>]+fonts\.google[^>]+>', '', html)
                    html = html.replace('loading="lazy"', 'loading="eager"')
                    body = html.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                if self.path.startswith("/__frame__/"):
                    parts = self.path.strip("/").split("/")
                    fw, fh = int(parts[1]), int(parts[2])
                    frame_html = (
                        "<!doctype html><html><head><meta charset='utf-8'>"
                        "<style>html,body{margin:0;padding:0;background:#fff;}</style></head>"
                        f"<body><iframe id='vp' src='/__e2e__.html' width='{fw}' height='{fh}' "
                        "style='border:0;display:block;'></iframe>"
                        "<pre id='frame-results' style='display:none'></pre>"
                        "<script>"
                        "const f=document.getElementById('vp');"
                        "f.addEventListener('load',()=>{"
                        "  const poll=setInterval(()=>{"
                        "    const el=f.contentDocument&&f.contentDocument.getElementById('e2e-results');"
                        "    if(el&&el.textContent){clearInterval(poll);document.getElementById('frame-results').textContent=el.textContent;}"
                        "  },80);"
                        "});"
                        "</script></body></html>"
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(frame_html)))
                    self.end_headers()
                    self.wfile.write(frame_html)
                    return
                if self.path == "/__mobile_shot__.html":
                    m_html = (
                        "<!doctype html><html><head><meta charset='utf-8'>"
                        "<style>html,body{margin:0;padding:0;background:#F6F7F8;}</style></head>"
                        "<body><iframe src='/__shot__.html' width='390' height='1080' "
                        "style='border:0;display:block;'></iframe></body></html>"
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(m_html)))
                    self.end_headers()
                    self.wfile.write(m_html)
                    return
                super().do_GET()

            def log_message(self, format, *args):
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.server:
            self.server.shutdown()
            self.server.server_close()


def run_probe_at_viewport(port: int, width: int, height: int) -> dict:
    browser = find_browser()
    use_frame = width < 520
    win_w = max(width, 600) if use_frame else width
    win_h = max(height, 700) if use_frame else height
    url = (
        f"http://127.0.0.1:{port}/__frame__/{width}/{height}"
        if use_frame
        else f"http://127.0.0.1:{port}/__e2e__.html"
    )
    marker = "frame-results" if use_frame else "e2e-results"

    with tempfile.TemporaryDirectory(prefix="portfolio-e2e-") as profile_dir:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--force-device-scale-factor=1",
            f"--user-data-dir={profile_dir}",
            f"--window-size={win_w},{win_h}",
            "--virtual-time-budget=4500",
            "--dump-dom",
            url,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)

    match = re.search(rf'<pre id="{marker}"[^>]*>(.*?)</pre>', proc.stdout, re.S)
    if not match:
        raise AssertionError(f"E2E probe missing at {width}x{height}. stderr={proc.stderr}")
    raw = (
        match.group(1)
        .replace("&quot;", '"')
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
    )
    return json.loads(raw)


def capture_screenshot(port: int, width: int, height: int, out_path: Path, path: str = "/__shot__.html") -> None:
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    with tempfile.TemporaryDirectory(prefix="portfolio-shot-") as profile_dir:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--force-device-scale-factor=1",
            "--hide-scrollbars",
            f"--user-data-dir={profile_dir}",
            f"--window-size={width},{height}",
            "--virtual-time-budget=4500",
            f"--screenshot={out_path}",
            f"http://127.0.0.1:{port}{path}",
        ]
        subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=True)


class TestPortfolioBrowserE2E(unittest.TestCase):
    def test_desktop_mobile_and_narrow_viewports_and_interactions(self) -> None:
        with PortfolioServer() as srv:
            desktop = run_probe_at_viewport(srv.port, 1440, 900)
            mobile = run_probe_at_viewport(srv.port, 390, 844)
            narrow = run_probe_at_viewport(srv.port, 320, 640)

            capture_screenshot(srv.port, 1440, 900, SHOTS_DIR / "desktop-hero-1440.png")
            capture_screenshot(srv.port, 1440, 7400, SHOTS_DIR / "desktop-full-1440.png")
            capture_screenshot(srv.port, 520, 1080, SHOTS_DIR / "mobile-hero-390.png", "/__mobile_shot__.html")

        self.assertEqual(mobile["overflow"]["innerWidth"], 390)
        self.assertEqual(narrow["overflow"]["innerWidth"], 320)

        for label, result in (("desktop", desktop), ("mobile", mobile), ("narrow", narrow)):
            self.assertEqual(result["errors"], [], f"Runtime errors on {label}: {result['errors']}")
            self.assertFalse(
                result["overflow"]["hasOverflow"],
                f"Horizontal overflow on {label}: {result['overflow']}",
            )
            self.assertGreaterEqual(len(result["imgs"]), 6, f"Missing rendered images on {label}")
            for img in result["imgs"]:
                self.assertTrue(
                    img["complete"] and img["naturalWidth"] > 0,
                    f"Broken image on {label}: {img}",
                )

        # Verify interactive behaviors on desktop and mobile
        self.assertTrue(desktop["certModalOpen"], "Certificate modal did not open")
        self.assertTrue(desktop["certModalHasPdfs"], "Certificate modal missing paper/cert PDF links")
        self.assertTrue(desktop["certModalClosed"], "Certificate modal did not close")
        self.assertTrue(mobile["navToggledOpen"], "Mobile navigation did not open on click")

        self.assertTrue((SHOTS_DIR / "desktop-hero-1440.png").is_file())
        self.assertTrue((SHOTS_DIR / "desktop-full-1440.png").is_file())
        self.assertTrue((SHOTS_DIR / "mobile-hero-390.png").is_file())


if __name__ == "__main__":
    unittest.main()
