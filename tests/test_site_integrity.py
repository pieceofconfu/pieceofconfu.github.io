"""Static HTML semantics, accessibility, asset link, and CSS token integrity tests."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = REPO_ROOT / "index.html"
STYLES_PATH = REPO_ROOT / "styles.css"

ALLOWED_EXTERNAL_PREFIXES = (
    "https://github.com/pieceofconfu",
    "https://www.linkedin.com/in/erim-onay-74007b28a",
    "https://fonts.googleapis.com",
    "https://fonts.gstatic.com",
    "https://pieceofconfu.github.io",
    "https://firsatradari.pieceofconfu.workers.dev",
)

PINNED_REPO_URLS = (
    "https://github.com/pieceofconfu/dart26",
    "https://github.com/pieceofconfu/firsatradari",
    "https://github.com/pieceofconfu/ModuraAR",
    "https://github.com/pieceofconfu/agent-office",
    "https://github.com/pieceofconfu/new_simu_rosnoetic",
    "https://github.com/pieceofconfu/koc_med_universty_windy_archery_challenge",
)

FORBIDDEN_STRINGS = (
    "TODO",
    "FIXME",
    "Lorem ipsum",
    "example.com",
    "Coming soon",
    "researchgate.net/search/publication",
)


class SiteHTMLInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.html_lang = ""
        self.ids: set[str] = set()
        self.headings: list[int] = []
        self.images: list[dict[str, str]] = []
        self.links: list[str] = []
        self.local_refs: list[str] = []
        self.metas: list[dict[str, str]] = []
        self.h1_text = ""
        self._in_h1 = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.html_lang = attr_map.get("lang", "")
        if "id" in attr_map and attr_map["id"]:
            self.ids.add(attr_map["id"])
        if re.fullmatch(r"h[1-6]", tag):
            level = int(tag[1])
            self.headings.append(level)
            if level == 1:
                self._in_h1 = True
        if tag == "img":
            self.images.append(attr_map)
            if attr_map.get("src"):
                self.local_refs.append(attr_map["src"])
        if tag == "a" and attr_map.get("href"):
            href = attr_map["href"]
            self.links.append(href)
            if not href.startswith(("#", "mailto:", "http://", "https://")):
                self.local_refs.append(href)
        if tag == "link" and attr_map.get("href"):
            href = attr_map["href"]
            if not href.startswith(("http://", "https://")):
                self.local_refs.append(href)
            else:
                self.links.append(href)
        if tag == "script" and attr_map.get("src"):
            self.local_refs.append(attr_map["src"])
        if tag == "meta":
            self.metas.append(attr_map)

    def handle_endtag(self, tag: str) -> None:
        if tag == "h1":
            self._in_h1 = False

    def handle_data(self, data: str) -> None:
        if self._in_h1:
            self.h1_text += data


class TestSiteIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html_text = INDEX_PATH.read_text(encoding="utf-8")
        cls.css_text = STYLES_PATH.read_text(encoding="utf-8")
        cls.inspector = SiteHTMLInspector()
        cls.inspector.feed(cls.html_text)

    def test_document_metadata_and_heading_hierarchy(self) -> None:
        self.assertEqual(self.inspector.html_lang, "en")
        self.assertEqual(self.inspector.headings.count(1), 1, "Must have exactly one <h1>")
        self.assertIn("robotics", self.inspector.h1_text.lower())

        prev = 1
        for level in self.inspector.headings:
            self.assertLessEqual(
                level - prev, 1, f"Heading level skipped: h{prev} -> h{level}"
            )
            prev = level

        self.assertIn("#top", self.inspector.links)
        self.assertIn("top", self.inspector.ids)

        meta_values = " ".join(m.get("content", "") for m in self.inspector.metas)
        self.assertIn("share.jpg", meta_values)

    def test_local_assets_exist_and_images_have_alt(self) -> None:
        self.assertGreaterEqual(len(self.inspector.images), 6)
        for img in self.inspector.images:
            src = img.get("src", "")
            if src.startswith("assets/icons/"):
                continue
            self.assertTrue(img.get("alt", "").strip(), f"Empty alt on {src}")

        for ref in self.inspector.local_refs:
            clean = ref.split("?")[0].split("#")[0]
            self.assertTrue(
                (REPO_ROOT / clean).is_file(), f"Missing local asset referenced in HTML: {ref}"
            )

    def test_pinned_github_repositories_present(self) -> None:
        for repo_url in PINNED_REPO_URLS:
            self.assertIn(repo_url, self.inspector.links, f"Missing pinned repo link: {repo_url}")

    def test_internal_anchors_and_external_link_whitelist(self) -> None:
        for href in self.inspector.links:
            if href.startswith("#"):
                target = href[1:]
                self.assertIn(target, self.inspector.ids, f"Broken anchor: {href}")
                continue
            if href.startswith("mailto:"):
                self.assertEqual(href, "mailto:erimonay.99@gmail.com")
                continue
            parsed = urlparse(href)
            if parsed.scheme in ("http", "https"):
                self.assertTrue(
                    href.startswith(ALLOWED_EXTERNAL_PREFIXES),
                    f"Unverified external URL: {href}",
                )

    def test_css_design_tokens_and_no_placeholders(self) -> None:
        for token in (
            "--p-bg: #e2e2e2",
            "--p-ink: #7d0c14",
            "Schibsted Grotesk",
            "assets/system.css",
            "assets/motion/motion.css",
            "assets/layout/layout.css",
            'data-moment="pinned-chapters"',
        ):
            self.assertIn(token, self.html_text, f"Missing tasteskill token/asset: {token}")

        for forbidden in FORBIDDEN_STRINGS:
            self.assertNotIn(forbidden, self.html_text, f"Forbidden placeholder found: {forbidden}")


if __name__ == "__main__":
    unittest.main()
