# 🧠 Cognitive AI Tracker

---

🔥 Overview

This project is an advanced, enterprise-grade continuous authentication and proctoring system that:

- Tracks user focus and fatigue using Computer Vision (MediaPipe & OpenCV)
- Continuously verifies user identity via Spatial Face Tracking and **Typing DNA** (Keystroke Biometrics)
- Dynamically adapts to room acoustics and hardware speeds
- Classifies cognitive states (Focused, Thinking, Distracted, Fatigued)
- Displays real-time biometric telemetry on a sleek desktop dashboard

👉 Designed to simulate a professional remote-proctoring or high-security corporate monitoring environment.

---

⚙️ Tech Stack

- Python 🐍  
- OpenCV 👁️  
- MediaPipe 🎭 (Facial Landmarks)
- PySide6 / PyQt 🖥️ (Desktop UI)
- Pynput ⌨️ (Keystroke Dynamics)
- Matplotlib 📊 (Session Analytics)
- SoundDevice & NumPy 🎙️ (Dynamic Audio Processing)

---

🧠 Key Features

🧬 1. Typing DNA (Continuous Authentication)
- Learns the user's unique typing rhythm during signup.
- Measures:
  - **Flight Time**: Speed between key presses.
  - **Dwell Time**: How long keys are held down.
- Constantly compares live typing to the baseline to ensure the authorized user is at the keyboard.
- 🚨 Triggers security lockdown if an imposter takes over.

👁️ 2. Advanced Vision Tracking
- **EAR (Eye Aspect Ratio):** Precisely measures the distance between eyelids to detect micro-sleeps, heavy blinking, and yawning.
- **Head Pose Stability:** Tracks nose coordinates to ensure the user is facing the workstation.
- **Phone Detection:** Uses heuristic facial ratios (tucked chin) to detect if the user is looking down at a mobile device.

🎙️ 3. Ambient Noise Filtering (Dynamic Audio)
- Continuously listens to the room and calculates an Exponential Moving Average of ambient noise.
- Filters out AC units and background hums.
- Only triggers the "Verbalizing" state when volume is mathematically 3x louder than the room's live baseline.

⚖️ 4. Time-Delta Scoring (Hardware Independent)
- Focus penalties are calculated using actual elapsed milliseconds (`delta_time`), NOT loop frames.
- Ensures a 100% fair penalty system whether running on a 15 FPS cheap laptop or a 60 FPS gaming rig.

📐 5. Spatial Face Tracking (IoU Algorithm)
- Uses Intersection over Union (IoU) with a 40% overlap threshold.
- Allows the user to naturally lean back, stretch, and shift in their chair without triggering false "User Not Detected" errors.

📊 6. Professional Live Dashboard
Displays:
- Live Focus & Fatigue Gauges
- Dynamic Line & Bar Charts (Focus Streak, Warnings)
- Live Webcam Feed
- Optional Live **WPM (Words Per Minute)** Typing Speed Test

---

🏗️ Project Structure (Logical Structure)

AI-Tracker/
│
├── analytics/
│   ├── graph.py
│   ├── logger.py
│   ├── session_stats.py
│
├── auth/
│   ├── face_recognizer.py
│   ├── face_register.py
│
├── control/
│   ├── session_control.py
│
├── core/
│   ├── state_manager.py
│
├── detection/
│   ├── audio_detector.py
│   ├── eye_tracker.py
│   ├── face_mesh.py
│   ├── head_pose.py
│   ├── mouth_detector.py
│   ├── phone_detector.py
│
├── engine/
│   ├── dna_engine.py
│   ├── fatigue_engine.py
│   ├── focus_engine.py
│   ├── state_engine.py
│   ├── warning_engine.py
│
├── input/
│   ├── keyboard_tracker.py
│
├── ui/
│   ├── dashboard_qt.py
│
├── data/
│   ├── logs/
│   ├── system/
│   ├── users/
│
├── config.py
└── main.py

---

⚙️ How It Works

🔄 Pipeline

1. **Input Layer:** Webcam captures frames, microphone captures audio, background thread logs keystrokes.
2. **Detection Layer:** MediaPipe extracts 468 facial landmarks.
3. **Engine Layer:** EAR, IoU, and Delta-Time math are computed to classify the user's state.
4. **State Engine:** Checks for specific behavioral combinations (e.g., Looking Away + Speaking = "Thinking" State).
5. **UI Layer:** PySide6 dashboard updates gauges, streak charts, and DNA match percentage in real-time.

---

🎮 Controls

| Action | Control |
| :--- | :--- |
| **Start Tracking** | Dashboard Button (Disables Keyboard UI Focus) |
| **WPM Speed Test** | Toggle Button (ON/OFF) |
| **Lock-in WPM Score** | Press `ESC` |
| **View Analytics** | "View Session Graph" Button (Post-Session) |

---

🚀 How to Run

1. **Install dependencies**
pip install -r requirements.txt

2. **Run the Application**
python main.py

---

📈 Performance

- **Frame-Rate Independent:** Scoring is perfectly consistent across all hardware.
- **Blink-Proof:** 1-second delay for fatigue, 2-second delay for focus loss. Prevents natural blinking from ruining scores.
- **Protected UI:** "Keyboard Firewall" prevents typing DNA tests from accidentally triggering UI buttons.

---

🏆 Highlights

✔ **Typing DNA Biometrics** (Flight/Dwell Time)
✔ **IoU Face Tracking** (Lean-back support)
✔ **Dynamic Audio Baseline** (Ambient noise rejection)
✔ **Time-Based Penalties** (Hardware fairness)
✔ **Enterprise-grade Proctoring Architecture**

---

🔮 Future Improvements

- Cloud-based DNA synchronization
- Advanced spoofing detection (Anti-photo/video replay)
- Gaze estimation (Screen coordinate tracking)
- Multi-monitor support

---

💼 Use Cases

- Remote University Examinations (Proctoring)
- High-Security Corporate Workstations
- Driver Alertness Monitoring
- Cognitive Ergonomics Research

---

👨‍💻 Author

**Dweep Gupta**
B.Tech CSE

---

⭐ Final Note

This project combines:

👉 Computer Vision (MediaPipe)
👉 Biometric Security (Keystroke Dynamics)
👉 Real-time Telemetry (PySide6)

to build a next-generation intelligent monitoring and authentication system.

---

🔥 Built to power the next generation of cognitive tracking and continuous biometric security