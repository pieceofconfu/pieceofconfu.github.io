/* Verified engineering portfolio data for Erim Onay. */
(function () {
  "use strict";

  const PORTFOLIO_DATA = Object.freeze({
    profile: Object.freeze({
      name: "Erim Onay",
      role: "Computer Engineering Senior",
      focus: "Defense Industry & Autonomous Robotics",
      university: "Kütahya Dumlupınar University",
      grade: "4th Year (Senior)",
      teamRole: "Computer Unit Lead — DART (Dumlupınar Ar-Ge Takımı)",
      competition: "TEKNOFEST 2025 Air Defense Systems Competition",
      email: "erimonay.99@gmail.com",
      linkedin: "https://www.linkedin.com/in/erim-onay-74007b28a/",
      github: "https://github.com/pieceofconfu",
    }),

    architectureNodes: Object.freeze([
      Object.freeze({
        id: "vision",
        shortLabel: "Camera & YOLOv8",
        layer: "Perception Layer",
        title: "Real-Time Target Detection & Hybrid Operator UI",
        summary:
          "Acquires live camera frames via OpenCV, detects targets with a trained Ultralytics YOLOv8 model, and converts target pixel offset from the optical center into angular error and stepper counts.",
        specs: Object.freeze([
          { label: "Detector", value: "Ultralytics YOLOv8 (best.pt) + OpenCV" },
          { label: "Step Ratio", value: "1600 steps / 360° (~4.4444 steps/deg)" },
          { label: "Hybrid GUI", value: "Kivy (interface_within) — 30 FPS autonomous / manual toggle" },
          { label: "Manual Input", value: "Serial joystick on /dev/ttyACM0 at 9600 baud" },
        ]),
        rationale:
          "Horizontal mirroring aligns camera coordinates with turret frame motion, while keeping an instant fallback from autonomous tracking to physical joystick override for competition safety.",
      }),
      Object.freeze({
        id: "control",
        shortLabel: "Control Law",
        layer: "Guidance & Estimation",
        title: "Direct, PD, and Kalman-Filtered Tracking Loops",
        summary:
          "Iterated across three distinct Python ROS nodes to suppress turret overshoot and measurement jitter when tracking moving aerial targets.",
        specs: Object.freeze([
          { label: "Direct Node", value: "abovsade.py — proportional pixel-to-step mapping" },
          { label: "PD Node", value: "abovpid.py — KP=0.1875, KD=0.375, FOV 30.0° × 10.0°" },
          { label: "Kalman Node", value: "abov.py — Q=0.001, R=0.04, K_A=1.65, Y deadband 0.20°" },
          { label: "ROS Telemetry", value: "Publishes x_pos_topic, y_pos_topic, kalman_x/y_topic" },
        ]),
        rationale:
          "Adding Kalman estimation and a 0.20° vertical deadband eliminates high-frequency micro-hunting on the pitch axis without sacrificing target lock responsiveness.",
      }),
      Object.freeze({
        id: "ros",
        shortLabel: "ROS 1 Bridge",
        layer: "Middleware & Operator Panel",
        title: "rosserial Hub & Physical Control Console",
        summary:
          "An Arduino Uno central bridge (uno/uno.ino) bridges the Ubuntu ROS 1 workspace to the embedded CAN network while reading physical safety switches and console buttons.",
        specs: Object.freeze([
          { label: "Link", value: "rosserial_python at 57600 baud (/dev/ttyUSB0)" },
          { label: "Subscribed", value: "x_pos_topic, y_pos_topic, shot_topic (std_msgs/Int32)" },
          { label: "Published", value: "new_x_pos_topic, new_y_pos_topic, button_data..4" },
          { label: "Panel Pins", value: "D5–D9 (INPUT_PULLUP): mode buttons, emergency stop, key switch" },
        ]),
        rationale:
          "Isolating ROS serial parsing onto a dedicated hub node decouples high-level computer vision latency from deterministic real-time step pulse generation.",
      }),
      Object.freeze({
        id: "can",
        shortLabel: "CAN Bus 125k",
        layer: "Deterministic Field Bus",
        title: "MCP2515 Multi-Node Command Protocol",
        summary:
          "Broadcasts compact signed step-delta and firing frames over a 125 kbps CAN Bus using MCP2515 SPI transceivers (CS on D10) for noise-resistant turret wiring.",
        specs: Object.freeze([
          { label: "Bit Rate", value: "125 kbps via MCP2515 (SPI, CS=D10)" },
          { label: "X-Axis Frame", value: "CAN ID 0x123 — 2-byte big-endian int16_t steps" },
          { label: "Y-Axis Frame", value: "CAN ID 0x122 — 2-byte big-endian int16_t steps" },
          { label: "Trigger Frame", value: "CAN ID 0x124 — 1-byte uint8_t shot command" },
        ]),
        rationale:
          "Standard automotive/defense-grade CAN framing allows independent axis controllers and firing subsystems to share a single twisted-pair bus with clean hardware fault isolation.",
      }),
      Object.freeze({
        id: "turret",
        shortLabel: "2-Axis Turret",
        layer: "Actuation Hardware",
        title: "Independent Pan/Tilt Stepper Motor Nodes",
        summary:
          "Two dedicated Arduino controllers (eksen_x_erim_yeni.ino and eksen_y_erim_yeni.ino) listen to their assigned CAN IDs and drive high-torque pan/tilt steppers on an aluminum extrusion chassis.",
        specs: Object.freeze([
          { label: "X Controller", value: "eksen_x_erim_yeni.ino (listens to CAN ID 0x123)" },
          { label: "Y Controller", value: "eksen_y_erim_yeni.ino (listens to CAN ID 0x122)" },
          { label: "Driver Pins", value: "dirPin=D8, stepPin=D9, MCP2515 CS=D10" },
          { label: "Mechanics", value: "3D-printed dual-axis gimbal mounted on aluminum extrusion frame" },
        ]),
        rationale:
          "Running each axis on its own microcontroller guarantees simultaneous, non-blocking pan and tilt motion with deterministic step timing.",
      }),
    ]),

    controllers: Object.freeze([
      Object.freeze({
        id: "direct",
        label: "Direct Proportional",
        file: "abovsade.py",
        rosNode: "yolov8_adim_yayinci",
        fov: "25.0° H × 8.0° V",
        deadband: "None",
        gains: "Direct pixel -> deg -> step (1600 steps / 360°)",
        extraTopics: "None",
        summary:
          "Baseline open-loop proportional mapper translating raw YOLOv8 bounding-box center offsets straight into X/Y step counts. Built to validate camera-to-turret calibration and direction signs before tuning feedback dynamics.",
      }),
      Object.freeze({
        id: "pd",
        label: "PD Control",
        file: "abovpid.py",
        rosNode: "yolov8_adim_yayinci",
        fov: "30.0° H × 10.0° V",
        deadband: "None",
        gains: "KP = 0.1875, KD = 0.375",
        extraTopics: "None",
        summary:
          "Introduces derivative damping on step error to counter turret inertia and overshoot during fast target slewing, delivering noticeably steadier convergence on moving aerial targets.",
      }),
      Object.freeze({
        id: "kalman",
        label: "Kalman Filter + Deadband",
        file: "abov.py",
        rosNode: "yolov8_adim_yayinci",
        fov: "25.0° H × 8.0° V",
        deadband: "0.20° on Y axis",
        gains: "Q = 0.001, R = 0.04, K_A = 1.65",
        extraTopics: "kalman_x_topic, kalman_y_topic (std_msgs/Float32)",
        summary:
          "Applies an OpenCV Kalman filter with tuned process/measurement noise covariances, an aggressiveness multiplier (K_A=1.65), and a 0.20° pitch deadband to track moving targets smoothly under noisy bounding-box jitter.",
      }),
    ]),

    projects: Object.freeze([
      Object.freeze({
        id: "dart26",
        name: "dart26",
        category: "Defense Robotics · Hardware-in-the-Loop",
        summary:
          "Two-axis autonomous and manual target-tracking air-defense platform combining YOLOv8 real-time vision, Kalman/PD control laws, ROS 1 rosserial, a 125 kbps MCP2515 CAN Bus protocol, Kivy hybrid operator UI, and independent Arduino stepper controllers.",
        stack: Object.freeze(["Python", "YOLOv8", "ROS 1", "CAN Bus (MCP2515)", "Arduino C++", "Kivy"]),
        url: "https://github.com/pieceofconfu/dart26",
        featured: true,
      }),
      Object.freeze({
        id: "firsatradari",
        name: "firsatradari",
        category: "Web Platform · Automated Opportunity Radar",
        summary:
          "Zero-cost Turkish web platform scanning 300+ funded Erasmus+, ESC volunteering, internship, summer school, and scholarship opportunities twice daily on Cloudflare Workers.",
        stack: Object.freeze(["Python", "Cloudflare Workers", "RSS/JSON Scrapers", "HTML/CSS/JS"]),
        url: "https://github.com/pieceofconfu/firsatradari",
        homepageUrl: "https://firsatradari.pieceofconfu.workers.dev",
        featured: true,
      }),
      Object.freeze({
        id: "moduraar",
        name: "ModuraAR",
        category: "Mobile 3D · Flutter Assembly Guide",
        summary:
          "Cross-platform Flutter mobile assembly guide with per-part QR lookup, offline Three.js 3D ghost-assembly silhouette, exploded view interpolation, and deterministic target alignment.",
        stack: Object.freeze(["Flutter", "Dart", "Three.js", "GLTF", "QR Lookup"]),
        url: "https://github.com/pieceofconfu/ModuraAR",
        featured: true,
      }),
      Object.freeze({
        id: "agent-office",
        name: "agent-office",
        category: "AI Tooling · Multi-Agent Control Dashboard",
        summary:
          "Local Python multi-agent control dashboard and 2.5D isometric virtual office visualizer for orchestrating autonomous research, planning, coding, testing, and editing agents.",
        stack: Object.freeze(["Python", "asyncio", "ThreadingHTTPServer", "HTML/CSS/JS"]),
        url: "https://github.com/pieceofconfu/agent-office",
        featured: true,
      }),
      Object.freeze({
        id: "new_simu_rosnoetic",
        name: "new_simu_rosnoetic",
        category: "Robotics Simulation · ROS Noetic & Gazebo",
        summary:
          "DART 2024–2025 full Gazebo simulation environment featuring a URDF pan/tilt camera turret with gazebo_ros_control position controllers, 22 dynamically moving red/blue balloon targets, live OpenCV crosshair overlay, multi-input teleop (joystick/mouse/keyboard), and projectile spawning.",
        stack: Object.freeze(["ROS Noetic", "Gazebo", "URDF", "Python", "OpenCV", "ros_control"]),
        url: "https://github.com/pieceofconfu/new_simu_rosnoetic",
        featured: true,
      }),
      Object.freeze({
        id: "windy-archery",
        name: "koc_med_universty_windy_archery_challenge",
        category: "Python Fundamentals · Simulation Exercise",
        summary:
          "Terminal-based Python archery scoring simulation modeling bounded coordinate validation, randomized two-axis wind deviation, Manhattan-distance scoring rings, and automated opponent turns.",
        stack: Object.freeze(["Python 3", "Algorithmic Scoring", "CLI"]),
        url: "https://github.com/pieceofconfu/koc_med_universty_windy_archery_challenge",
        featured: false,
      }),
    ]),

    publications: Object.freeze([
      Object.freeze({
        id: "pub-yolov8",
        title: "Real-Time Object Detection and Tracking Using YOLOv8 Architecture",
        originalTitle: "YOLOv8 ile Gerçek Zamanlı Nesne Tespiti ve Takibi",
        authors: "Erim Onay, Süleyman Başağaç, Merve Seda Tang, İnci Umakoğlu, Hamdi Melih Saraoğlu",
        venue:
          "International Euro-Mediterranean Congress on Higher Education, Scientific Research and Innovation (IKSAD Institute & EMUNI)",
        date: "November 17, 2025",
        location: "EMUNI University, Piran, Slovenia",
        isbn: "979-8-89695-260-2",
        pages: "pp. 264–269",
        affiliation: "Kütahya Dumlupınar University",
        summary:
          "Investigates low-latency real-time object detection and continuous target tracking pipelines built on YOLOv8 for autonomous robotics and defense vision applications.",
        paperPdf: "assets/docs/paper-yolov8-tracking.pdf",
        certPdf: "assets/docs/cert-yolov8-tracking.pdf",
        certImg: "assets/img/cert-yolov8-tracking.jpg",
      }),
      Object.freeze({
        id: "pub-laser-air-defense",
        title: "Low Altitude Laser Destruction Air Defence System Design",
        originalTitle: "Alçak İrtifa Lazer İmhalı Hava Savunma Sistemi Tasarımı",
        authors: "Süleyman Başağaç, Erim Onay, Merve Seda Tang, İnci Umakoğlu, Hamdi Melih Saraoğlu",
        venue:
          "International Euro-Mediterranean Congress on Higher Education, Scientific Research and Innovation (IKSAD Institute & EMUNI)",
        date: "November 17, 2025",
        location: "EMUNI University, Piran, Slovenia",
        isbn: "979-8-89695-260-2",
        pages: "pp. 270–275",
        affiliation: "Kütahya Dumlupınar University",
        summary:
          "Presents the system architecture, target tracking methodology, and engineering design of a very short-range low-altitude directed-energy laser air-defense platform against asymmetric aerial threats.",
        paperPdf: "assets/docs/paper-laser-air-defense.pdf",
        certPdf: "assets/docs/cert-laser-air-defense.pdf",
        certImg: "assets/img/cert-laser-air-defense.jpg",
      }),
    ]),

    gallery: Object.freeze([
      Object.freeze({
        id: "field-console",
        src: "assets/img/field-console-ui.jpg",
        width: 768,
        height: 1024,
        orientation: "portrait",
        alt: "Erim Onay and DART teammates operating the custom joystick console and live target-tracking laptop UI inside the TEKNOFEST 2025 Air Defense Systems arena",
        title: "Live Competition Console Operation",
        context: "TEKNOFEST 2025 Air Defense Systems · Real-time tracking UI & custom joystick panel",
      }),
      Object.freeze({
        id: "lab-turret",
        src: "assets/img/lab-turret-frame.jpg",
        width: 1024,
        height: 682,
        orientation: "landscape",
        alt: "DART engineering bench showing the 3D-printed dual-axis blue turret gimbal mounted on an aluminum extrusion frame during wiring integration",
        title: "Dual-Axis Gimbal Assembly",
        context: "DART R&D Lab · 3D-printed pan/tilt mechanism & stepper harness integration",
      }),
      Object.freeze({
        id: "lab-wiring",
        src: "assets/img/lab-bench-wiring.jpg",
        width: 1024,
        height: 682,
        orientation: "landscape",
        alt: "Erim Onay and teammates inspecting and calibrating the dual-axis turret electronics at the DART workshop bench",
        title: "Bench Calibration & Hardware Debug",
        context: "DART R&D Lab · Axis alignment and embedded controller bench testing",
      }),
      Object.freeze({
        id: "field-team",
        src: "assets/img/field-dart-team.jpg",
        width: 768,
        height: 1024,
        orientation: "portrait",
        alt: "DART (Dumlupınar Ar-Ge Takımı) team operating their air-defense control station alongside TEKNOFEST competition referees",
        title: "DART Field Run Under Referee Review",
        context: "TEKNOFEST 2025 · Mission execution with competition technical judges",
      }),
      Object.freeze({
        id: "outreach-podium",
        src: "assets/img/outreach-podium.jpg",
        width: 768,
        height: 1024,
        orientation: "portrait",
        alt: "Erim Onay delivering a technical presentation at the Kütahya Provincial Directorate of National Education podium in front of a TEKNOFEST banner",
        title: "Technical Presentation & Outreach",
        context: "Kütahya Provincial Directorate of National Education · Sharing DART & TEKNOFEST engineering experience",
      }),
    ]),

    capabilities: Object.freeze([
      Object.freeze({
        group: "Robotics & Simulation",
        items: Object.freeze(["ROS 1 (Noetic)", "Gazebo", "URDF Modeling", "gazebo_ros_control", "rosserial"]),
      }),
      Object.freeze({
        group: "Computer Vision & Control",
        items: Object.freeze(["YOLOv8 (Ultralytics)", "OpenCV", "Kalman Filtering", "PD Control", "Real-Time Target Tracking"]),
      }),
      Object.freeze({
        group: "Embedded & Field Protocols",
        items: Object.freeze(["Arduino (C++)", "CAN Bus (MCP2515, 125 kbps)", "SPI", "Stepper Motor Control", "Serial / UART"]),
      }),
      Object.freeze({
        group: "Languages & Engineering Tools",
        items: Object.freeze(["Python", "C / C++", "HTML / CSS / JavaScript", "Kivy GUI", "Git & Linux (Ubuntu)"]),
      }),
    ]),
  });

  window.PORTFOLIO_DATA = PORTFOLIO_DATA;
})();
