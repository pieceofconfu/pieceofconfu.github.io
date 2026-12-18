# pieceofconfu.github.io

Personal engineering portfolio for **Erim Onay** — Computer Engineering senior at Kütahya Dumlupınar University and Computer Unit Lead at **DART (Dumlupınar Ar-Ge Takımı)** for the TEKNOFEST 2025 Air Defense Systems Competition.

Live site: [https://pieceofconfu.github.io/](https://pieceofconfu.github.io/)

---

## Highlights

- **Zero-dependency static site:** Built with semantic HTML5, custom CSS3 (`IBM Plex Sans` & `IBM Plex Mono`), and vanilla JavaScript deployed directly on GitHub Pages (`.nojekyll`, no build pipeline required).
- **Interactive DART Signal-Chain Explorer:** Click through the five hardware-in-the-loop layers (*Camera & YOLOv8* → *Control Law* → *ROS 1 Bridge* → *CAN Bus 125k* → *2-Axis Turret*) to inspect real topics, CAN IDs, and pinouts from `dart26`.
- **Controller Comparison Tabs:** Keyboard-accessible tablist (`ArrowLeft`/`ArrowRight`) comparing the Direct (`abovsade.py`), PD (`abovpid.py`), and Kalman-filtered (`abov.py`) tracking nodes.
- **Filterable Engineering Projects & Field/Lab Lightbox:** Project showcase with category filtering and an accessible image lightbox featuring keyboard navigation and focus trapping.
- **Automated Verification Suite:** Python `unittest` suite covering pure JS logic, asset integrity, HTML/meta structure, and headless Chrome E2E verification.

---

## Repository Structure

| File / Directory | Purpose |
| :--- | :--- |
| `index.html` | Single-page semantic portfolio layout with OpenGraph/Twitter metadata and ARIA landmarks. |
| `styles.css` | Technical-dossier design system, responsive grids, high-contrast color tokens, and lightbox styling. |
| `src/data.js` | Frozen structured dataset (`PORTFOLIO_DATA`) for profile metadata, architecture nodes, controllers, projects, and gallery items. |
| `src/logic.js` | Pure lookup and filter helpers (`PORTFOLIO_LOGIC`) separated for testability. |
| `src/main.js` | Interactive UI controller for the architecture explorer, controller tabs, project filters, mobile nav, and lightbox. |
| `assets/img/` | Optimized field/lab photography (`hero-teknofest.jpg`, `field-dart-team.jpg`, `field-console-ui.jpg`, `lab-turret-frame.jpg`, `lab-bench-wiring.jpg`, `outreach-podium.jpg`, `og-card.jpg`) and SVG favicon. |
| `scripts/optimize_images.ps1` | PowerShell image resizing and optimization script for portfolio assets. |
| `tests/` | Automated test suite (`test_logic.py`, `test_assets.py`, `test_site_integrity.py`, `test_browser_e2e.py`). |
| `.nojekyll` | Disables Jekyll processing on GitHub Pages. |

---

## Local Preview & Testing

Serve the static site locally with Python:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000` in your browser.

Run the test suite:

```bash
python -m unittest discover -s tests -v
```
