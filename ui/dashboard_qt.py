import cv2
import time
import threading

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QStackedWidget, QLineEdit, QComboBox
)

from PySide6.QtCore import Qt, Signal, QObject, QRect
from PySide6.QtGui import QImage, QPixmap, QPainter, QColor, QPen, QPainterPath, QFont

# --- ANALYTICS & CONTROL ---
from analytics.session_stats import load_session, compute_stats
from analytics.graph import plot_session
from analytics.logger import create_session, log_data
from control.session_control import signup_user, login_user, logout_user
from core.state_manager import SystemState
from auth.face_register import calibrate_user_face
from auth.face_recognizer import is_same_face
from config import WARNING_DISPLAY_TIME

# --- ENGINES & DETECTION ---
from detection.face_mesh import get_landmarks
from detection.eye_tracker import is_looking_forward
from detection.mouth_detector import detect_yawn
from detection.audio_detector import is_speaking
from detection.head_pose import is_head_stable
from detection.phone_detector import is_using_phone
from input.keyboard_tracker import typing_sensor  # Typing Sensor

from engine.focus_engine import calculate_focus
from engine.fatigue_engine import calculate_fatigue
from engine.state_engine import classify_state
from engine.warning_engine import check_warning
from engine.dna_engine import calculate_dna_match     # DNA Math

# ==========================================
# UI COMPONENTS (Gauges & Charts)
# ==========================================
class GaugeWidget(QWidget):
    def __init__(self, color="#00e5ff"):
        super().__init__()
        self.value = 0
        self.color = color
        self.setMinimumSize(180, 180)

    def update_value(self, val):
        self.value = val
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        size = min(self.width(), self.height())
        x_offset = (self.width() - size) // 2
        y_offset = (self.height() - size) // 2
        rect = QRect(x_offset, y_offset, size, size).adjusted(20, 20, -20, -20)

        painter.setPen(QPen(QColor("#2a3645"), 15, Qt.DashLine, Qt.RoundCap))
        painter.drawArc(rect, 0, 360 * 16)

        painter.setPen(QPen(QColor(self.color), 15, Qt.SolidLine, Qt.RoundCap))
        span_angle = int(-(self.value / 100) * 360 * 16)
        painter.drawArc(rect, 90 * 16, span_angle)

        painter.setPen(QColor("white"))
        painter.setFont(QFont("Arial", 22, QFont.Bold))
        painter.drawText(rect, Qt.AlignCenter, f"{self.value}%")

class LineChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.data = [0] * 10
        self.setMinimumSize(200, 120)

    def update_value(self, val):
        self.data.append(val)
        if len(self.data) > 10: self.data.pop(0)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        max_val = max(50, max(self.data)) 
        
        painter.setPen(QPen(QColor("#2a3645"), 1))
        painter.drawLine(10, h-10, w-10, h-10)

        painter.setPen(QPen(QColor("#00e5ff"), 2))
        path = QPainterPath()
        for i, val in enumerate(self.data):
            x = 10 + (i / 9) * (w - 20)
            y = (h - 10) - (val / max_val) * (h - 20)
            if i == 0: path.moveTo(x, y)
            else: path.lineTo(x, y)
        painter.drawPath(path)

        painter.setBrush(QColor("#00e5ff"))
        for i, val in enumerate(self.data):
            x = 10 + (i / 9) * (w - 20)
            y = (h - 10) - (val / max_val) * (h - 20)
            painter.drawEllipse(int(x)-4, int(y)-4, 8, 8)

class BarChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.data = [0] * 8
        self.setMinimumSize(150, 120)

    def update_value(self, val):
        self.data.append(val)
        if len(self.data) > 8: self.data.pop(0)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        
        painter.setPen(QPen(QColor("#2a3645"), 1))
        painter.drawLine(5, h-10, w-5, h-10)

        max_val = max(5, max(self.data))
        bar_w = (w - 20) / 8 - 4
        
        painter.setBrush(QColor("#ff4d4d"))
        painter.setPen(Qt.NoPen)
        for i, val in enumerate(self.data):
            bar_h = (val / max_val) * (h - 20)
            x = 10 + i * ((w - 20) / 8) + 2
            y = h - 10 - bar_h
            painter.drawRect(int(x), int(y), int(bar_w), int(bar_h))

# ==========================================
# THREAD SIGNALS
# ==========================================
class TrackerSignals(QObject):
    update_frame = Signal(QImage)
    update_stats = Signal(int, int, str, int, int, float) # Added float for DNA score
    update_warnings = Signal(int)
    show_warning_msg = Signal(str)
    session_finished = Signal()
    update_wpm = Signal(float, bool) # Sends WPM & Finish Status

# ==========================================
# MAIN DASHBOARD CLASS
# ==========================================
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cognitive AI Tracker")
        self.setGeometry(100, 100, 1250, 700)
        self.setStyleSheet("background-color: #121820; color: white;")

        self.state = SystemState()
        self.focus_streak = 0
        self.max_focus_streak = 0
        self.prev_x = None
        self.session_file = None
        self.start_time = None
        self.eye_history = []
        self.yawn_history = []
        self.speaking_history = []
        self.is_signup_mode = False

        self.setup_auth_ui()
        self.setup_dashboard_ui()

        self.signals = TrackerSignals()
        self.signals.update_frame.connect(self.set_camera_frame)
        self.signals.update_stats.connect(self.refresh_ui_stats)
        self.signals.update_warnings.connect(self.warnings_chart.update_value)
        self.signals.show_warning_msg.connect(self.display_warning)
        self.signals.session_finished.connect(self.end_session)
        self.signals.update_wpm.connect(self.refresh_wpm)

        self.setCurrentIndex(0) 

    # --- AUTHENTICATION UI ---
    def setup_auth_ui(self):
        auth_widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Cognitive AI Tracker")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #00e5ff;")
        title.setAlignment(Qt.AlignCenter)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setFixedSize(300, 40)
        self.username_input.setStyleSheet("background-color: #1e2630; border: 1px solid #2a3645; padding: 5px; border-radius: 5px;")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedSize(300, 40)
        self.password_input.setStyleSheet("background-color: #1e2630; border: 1px solid #2a3645; padding: 5px; border-radius: 5px;")
        
        self.username_input.returnPressed.connect(self.handle_auth)
        self.password_input.returnPressed.connect(self.handle_auth)

        self.auth_btn = QPushButton("Login")
        self.auth_btn.setFixedSize(300, 40)
        self.auth_btn.setStyleSheet("background-color: #00e5ff; color: black; font-weight: bold; border-radius: 5px;")
        self.auth_btn.clicked.connect(self.handle_auth)

        self.toggle_mode_btn = QPushButton("Don't have an account? Signup")
        self.toggle_mode_btn.setFlat(True)
        self.toggle_mode_btn.setStyleSheet("color: #a0aab5;")
        self.toggle_mode_btn.clicked.connect(self.toggle_auth_mode)

        self.auth_msg = QLabel("")
        self.auth_msg.setAlignment(Qt.AlignCenter)

        layout.addWidget(title)
        layout.addSpacing(30)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addSpacing(10)
        layout.addWidget(self.auth_btn)
        layout.addWidget(self.toggle_mode_btn)
        layout.addWidget(self.auth_msg)
        auth_widget.setLayout(layout)
        self.addWidget(auth_widget)

    def toggle_auth_mode(self):
        self.is_signup_mode = not self.is_signup_mode
        self.username_input.clear()
        self.password_input.clear()
        self.auth_msg.setText("")
        if self.is_signup_mode:
            self.auth_btn.setText("Signup")
            self.toggle_mode_btn.setText("Already have an account? Login")
            self.auth_msg.setText("💡 Tip: You will calibrate your Typing DNA next.")
            self.auth_msg.setStyleSheet("color: #a0aab5;")
        else:
            self.auth_btn.setText("Login")
            self.toggle_mode_btn.setText("Don't have an account? Signup")

    def handle_auth(self):
        u = self.username_input.text()
        p = self.password_input.text()

        if self.is_signup_mode:
            # Quick temporary baseline for signup
            success, msg = signup_user(u, p)
            self.auth_msg.setText(msg)
            self.auth_msg.setStyleSheet(f"color: {'#00e5ff' if success else '#ff4d4d'};")
            if success:
                self.toggle_auth_mode() # Switch back to login
        else:
            success, msg = login_user(self.state, u, p)
            if success:
                self.user_label.setText(f"User: {u}")
                self.setCurrentIndex(1) 
                self.auth_msg.setText("")
            else:
                self.auth_msg.setText(msg)
                self.auth_msg.setStyleSheet("color: #ff4d4d;")

    # --- MAIN DASHBOARD UI ---
    def setup_dashboard_ui(self):
        dash_widget = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)

        left_layout = QVBoxLayout()
        self.user_label = QLabel("User: User Name")
        self.user_label.setStyleSheet("font-size: 14px; color: #a0aab5;")
        
        # DNA Label added below username
        self.dna_label = QLabel("🧬 DNA Match: 100%")
        self.dna_label.setStyleSheet("font-size: 14px; color: #00e5ff; font-weight: bold;")

        left_layout.addWidget(self.user_label, alignment=Qt.AlignLeft | Qt.AlignTop)
        left_layout.addWidget(self.dna_label, alignment=Qt.AlignLeft | Qt.AlignTop)
        left_layout.addStretch(1)

        gauges_layout = QHBoxLayout()
        gauges_layout.setSpacing(20)

        focus_vbox = QVBoxLayout()
        self.focus_gauge = GaugeWidget(color="#00e5ff")
        focus_lbl = QLabel("FOCUS")
        focus_lbl.setStyleSheet("color: #a0aab5; font-weight: bold;")
        focus_vbox.addWidget(self.focus_gauge, alignment=Qt.AlignCenter)
        focus_vbox.addWidget(focus_lbl, alignment=Qt.AlignCenter)

        fatigue_vbox = QVBoxLayout()
        self.fatigue_gauge = GaugeWidget(color="#ff4d4d")
        fatigue_lbl = QLabel("FATIGUE")
        fatigue_lbl.setStyleSheet("color: #a0aab5; font-weight: bold;")
        fatigue_vbox.addWidget(self.fatigue_gauge, alignment=Qt.AlignCenter)
        fatigue_vbox.addWidget(fatigue_lbl, alignment=Qt.AlignCenter)

        gauges_layout.addLayout(focus_vbox)
        gauges_layout.addLayout(fatigue_vbox)

        left_layout.addLayout(gauges_layout)
        left_layout.addSpacing(50)

        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(30)

        streak_vbox = QVBoxLayout()
        self.streak_chart = LineChartWidget()
        streak_lbl = QLabel("FOCUS STREAK")
        streak_lbl.setStyleSheet("color: #a0aab5; font-weight: bold;")
        streak_vbox.addWidget(self.streak_chart)
        streak_vbox.addWidget(streak_lbl, alignment=Qt.AlignCenter)

        warn_vbox = QVBoxLayout()
        self.warnings_chart = BarChartWidget()
        warn_lbl = QLabel("WARNINGS")
        warn_lbl.setStyleSheet("color: #a0aab5; font-weight: bold;")
        warn_vbox.addWidget(self.warnings_chart)
        warn_vbox.addWidget(warn_lbl, alignment=Qt.AlignCenter)

        charts_layout.addLayout(streak_vbox)
        charts_layout.addLayout(warn_vbox)

        left_layout.addLayout(charts_layout)
        left_layout.addStretch(2)

        center_layout = QVBoxLayout()
        center_layout.setAlignment(Qt.AlignCenter)

        self.timer_dropdown = QComboBox()
        self.timer_dropdown.addItems(["30 Mins", "60 Mins", "90 Mins", "120 Mins"])
        self.timer_dropdown.setStyleSheet("""
            QComboBox {
                background-color: #1e2630; color: white; font-size: 16px; font-weight: bold;
                border: 2px solid #2a3645; border-radius: 5px; padding: 10px;
            }
        """)
        
        btn_style = """
            QPushButton {
                background-color: #1e2630; color: #00e5ff; font-size: 16px; font-weight: bold;
                border: 2px solid #00e5ff; border-radius: 10px; padding: 15px;
            }
            QPushButton:hover { background-color: #00e5ff; color: #121820; }
        """
        
        self.start_btn = QPushButton("Start Tracking")
        self.start_btn.setStyleSheet(btn_style)
        self.start_btn.clicked.connect(self.toggle_tracking)

        self.state_label = QLabel("State: Idle")
        self.state_label.setStyleSheet("font-size: 18px; color: #00e5ff;")
        self.state_label.setAlignment(Qt.AlignCenter)
        self.state_label.setFixedHeight(35)

        self.graph_btn = QPushButton("View Session Graph")
        self.graph_btn.setStyleSheet(btn_style)
        self.graph_btn.clicked.connect(self.show_graph)

        self.system_warning_label = QLabel("")
        self.system_warning_label.setStyleSheet("color: #ff4d4d; font-size: 16px; font-weight: bold;")
        self.system_warning_label.setAlignment(Qt.AlignCenter)
        self.system_warning_label.setFixedSize(350, 55)

        center_layout.addStretch()
        center_layout.addWidget(self.timer_dropdown)
        center_layout.addSpacing(10)
        center_layout.addWidget(self.start_btn)
        center_layout.addSpacing(20)
        center_layout.addWidget(self.state_label)
        center_layout.addSpacing(40)
        center_layout.addWidget(self.graph_btn)
        center_layout.addSpacing(30)
        center_layout.addWidget(self.system_warning_label)
        center_layout.addStretch()

        right_layout = QVBoxLayout()
        self.status_label = QLabel("STATUS: Idle")
        self.status_label.setStyleSheet("font-size: 14px; color: #00e5ff;")

        self.session_time_lbl = QLabel("SESSION TIME: 0s")
        self.session_time_lbl.setStyleSheet("font-size: 18px; color: white;")
        
        self.camera_view = QLabel("WEB CAM")
        self.camera_view.setAlignment(Qt.AlignCenter)
        self.camera_view.setStyleSheet("background-color: #000; border: 2px solid #2a3645; border-radius: 10px;")
        self.camera_view.setFixedSize(480, 360)

        # WPM UI COMPONENTS ---
        self.wpm_toggle_btn = QPushButton("Typing Speed Test: OFF")
        self.wpm_toggle_btn.setCheckable(True)
        self.wpm_toggle_btn.setFixedSize(250, 40)
        self.wpm_toggle_btn.setStyleSheet("""
            QPushButton { background-color: #1e2630; color: #a0aab5; font-weight: bold; border: 2px solid #2a3645; border-radius: 5px; }
            QPushButton:checked { background-color: #00e5ff; color: #121820; border: 2px solid #00e5ff; }
        """)
        self.wpm_toggle_btn.clicked.connect(self.toggle_wpm)

        self.wpm_display_lbl = QLabel("")
        self.wpm_display_lbl.setStyleSheet("font-size: 18px; color: #00e5ff; font-weight: bold;")
        self.wpm_display_lbl.setAlignment(Qt.AlignCenter)
        self.wpm_display_lbl.setFixedHeight(30)

        self.logout_btn = QPushButton("LOGOUT")
        self.logout_btn.setStyleSheet(btn_style.replace("#00e5ff", "#ff4d4d"))
        self.logout_btn.setFixedSize(150, 55)
        self.logout_btn.clicked.connect(self.logout)

        right_layout.addWidget(self.status_label, alignment=Qt.AlignRight | Qt.AlignTop)
        right_layout.addSpacing(20)
        right_layout.addWidget(self.session_time_lbl)
        right_layout.addWidget(self.camera_view)
        right_layout.addSpacing(15)
        right_layout.addWidget(self.wpm_toggle_btn, alignment=Qt.AlignCenter)
        right_layout.addWidget(self.wpm_display_lbl, alignment=Qt.AlignCenter)
        right_layout.addStretch() 
        right_layout.addWidget(self.logout_btn, alignment=Qt.AlignRight)
        right_layout.addSpacing(15)

        main_layout.addLayout(left_layout, 4)
        main_layout.addLayout(center_layout, 2)
        main_layout.addLayout(right_layout, 4)

        # --- THE KEYBOARD FIREWALL ---
        # This completely unplugs the UI from your keyboard so the spacebar does nothing.
        self.start_btn.setFocusPolicy(Qt.NoFocus)
        self.graph_btn.setFocusPolicy(Qt.NoFocus)
        self.logout_btn.setFocusPolicy(Qt.NoFocus)
        self.timer_dropdown.setFocusPolicy(Qt.NoFocus)
        self.wpm_toggle_btn.setFocusPolicy(Qt.NoFocus)

        dash_widget.setLayout(main_layout)
        self.addWidget(dash_widget)

    # --- TRACKING LOGIC ---
    def toggle_tracking(self):
        self.setFocus()

        if not self.state.tracking_active:
            self.system_warning_label.setText("")
            self.system_warning_label.setStyleSheet("color: #ff4d4d; font-size: 16px; font-weight: bold;")
            self.focus_streak = 0
            self.max_focus_streak = 0
            self.session_file = create_session(self.state.current_user)
            self.start_time = time.time()
            self.last_logged_time = -1
            
            mins = int(self.timer_dropdown.currentText().split()[0])
            self.target_session_time = mins * 60

            self.status_label.setText("STATUS: Calibrating...")
            self.state.user_face_box = calibrate_user_face()

            self.state.tracking_active = True
            self.start_btn.setText("Stop Tracking")
            self.status_label.setText("STATUS: Active")
            self.timer_dropdown.setEnabled(False)
            
            typing_sensor.start() # Turn on the keystroke listener
            threading.Thread(target=self.tracking_loop, daemon=True).start()
        else:
            self.end_session()

    def end_session(self):
        if typing_sensor.wpm_active:
            self.refresh_wpm(typing_sensor.get_wpm(), True)

        self.state.tracking_active = False
        typing_sensor.stop() # Turn off the keystroke listener
        
        self.camera_view.clear()
        self.camera_view.setText("WEB CAM")
        
        self.start_btn.setText("Start Tracking")
        self.status_label.setText("STATUS: Stopped")
        self.timer_dropdown.setEnabled(True)
        
        data = load_session(self.session_file)
        stats = compute_stats(data)
        if stats:
            avg_foc = stats["avg_focus"]
            streak_bonus = self.max_focus_streak * 0.5
            warn_penalty = self.state.warning_count * 5
            final_score = max(0, min(100, avg_foc + streak_bonus - warn_penalty))
            
            summary = (f"Session Done | Score: {round(final_score,1)}/100\n"
                       f"Warnings: {self.state.warning_count} | Max Streak: {self.max_focus_streak}")
            
            self.system_warning_label.setStyleSheet("color: #00e5ff; font-size: 16px; font-weight: bold;")
            self.system_warning_label.setText(summary)
            
            self.focus_gauge.update_value(0)
            self.fatigue_gauge.update_value(0)
            self.state_label.setText("State: Idle")
            self.session_time_lbl.setText(f"SESSION TIME: {stats['total_time']}s")
            self.dna_label.setText("🧬 DNA Match: 100%") # Reset DNA label
            
            self.streak_chart.data = [0] * 10
            self.streak_chart.update()
            self.warnings_chart.data = [0] * 8
            self.warnings_chart.update()

    def tracking_loop(self):
        cap = cv2.VideoCapture(0)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        while self.state.tracking_active:
            ret, frame = cap.read()
            if not ret: continue
            
            frame = cv2.flip(frame, 1)
            current_time = int(time.time() - self.start_time)

            if current_time >= self.target_session_time:
                self.signals.session_finished.emit()
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w
            qimg = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
            self.signals.update_frame.emit(qimg)

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            valid_face = False
            for face in faces:
                if is_same_face(self.state.user_face_box, face):
                    valid_face = True
                    self.state.user_face_box = face
                    break

            if not valid_face:
                self.signals.show_warning_msg.emit("User not detected")
                self.signals.update_stats.emit(0, 0, "Absent", 0, current_time, 0.0)
                continue

            landmarks_list = get_landmarks(frame)
            if not landmarks_list: continue
            landmarks = landmarks_list[0]

            eye_raw = is_looking_forward(landmarks)
            yawn_raw = detect_yawn(landmarks, self.state)
            speaking_raw = is_speaking()
            
            phone_detected = is_using_phone(landmarks) # Check phone heuristic

            # --- Precise Stopwatch Delays ---
            if eye_raw:
                self.eyes_closed_start = None
                closed_duration = 0.0
            else:
                if getattr(self, "eyes_closed_start", None) is None:
                    self.eyes_closed_start = time.time()
                closed_duration = time.time() - self.eyes_closed_start

            eye_for_fatigue = closed_duration < 1.0  # 1-second delay for Fatigue
            eye_for_focus = closed_duration < 2.0    # 2-second delay for Focus/Warnings
            eye = eye_for_fatigue  # Used for text state classification

            # Keep Yawn & Speaking smoothing
            self.yawn_history.append(1 if yawn_raw else 0)
            self.speaking_history.append(1 if speaking_raw else 0)

            if len(self.yawn_history) > 5: self.yawn_history.pop(0)
            if len(self.speaking_history) > 5: self.speaking_history.pop(0)

            yawn = sum(self.yawn_history) >= 3
            speaking = sum(self.speaking_history) >= 3

            curr_x = landmarks.landmark[1].x
            stable = True if self.prev_x is None else is_head_stable(self.prev_x, curr_x)
            self.prev_x = curr_x

            # --- FOCUS CALCULATION (Time-Rate Independent) ---
            current_loop_time = time.time()
            delta_time = current_loop_time - getattr(self, "last_loop_time", current_loop_time)
            self.last_loop_time = current_loop_time

            if not eye_for_focus or phone_detected:
                # Add actual seconds away, instead of frames
                self.state.away_time = getattr(self.state, "away_time", 0.0) + delta_time
            else:
                # Recover focus 2x as fast as it is lost
                self.state.away_time = max(0.0, getattr(self.state, "away_time", 0.0) - (delta_time * 2))

            focus = calculate_focus(self.state.away_time, speaking, stable, self.state.warning_count)
            
            # --- FATIGUE CALCULATION (Uses 1-second delay) ---
            fatigue = calculate_fatigue(yawn, eye_for_fatigue)
            
            # --- DNA LOGIC & STATE ENGINE ---
            current_rhythm = typing_sensor.get_current_rhythm()
            dna_score = calculate_dna_match(self.state.dna_baseline, current_rhythm)
            state = classify_state(focus, fatigue, eye, speaking, phone_detected)

            if current_time != getattr(self, "last_streak_time", -1):
                if focus > 60:
                    self.focus_streak += 1
                    self.max_focus_streak = max(self.max_focus_streak, self.focus_streak)
                else:
                    self.focus_streak = 0
                self.last_streak_time = current_time

            self.state.focus_score = focus
            self.state.fatigue_score = fatigue
            self.state.current_state = state
            self.state.dna_score = dna_score

            warning = check_warning(self.state)

            # --- WPM EMITTER ---
            if typing_sensor.wpm_active:
                self.signals.update_wpm.emit(typing_sensor.get_wpm(), False)
            elif typing_sensor.wpm_finished:
                self.signals.update_wpm.emit(typing_sensor.get_wpm(), True)
                typing_sensor.wpm_finished = False # Reset so it stops emitting
            
            # Check DNA Security Threat
            if dna_score < 60:
                self.signals.show_warning_msg.emit("🚨 SECURITY: Unrecognized Typing DNA!")
            elif warning:
                self.signals.show_warning_msg.emit(warning)
                
            if self.state.warning_count != getattr(self, "last_chart_count", -1):
                self.signals.update_warnings.emit(self.state.warning_count)
                self.last_chart_count = self.state.warning_count

            self.signals.update_stats.emit(focus, fatigue, state, self.focus_streak, current_time, dna_score)

            if current_time - self.last_logged_time >= 2:
                log_data(self.session_file, {
                  "time": current_time, "focus": focus, "fatigue": fatigue, "state": state
                })
                self.last_logged_time = current_time
            
        cap.release()

    # --- UI UPDATER SLOTS ---
    def set_camera_frame(self, qimg):
        if not self.state.tracking_active: return
        pixmap = QPixmap.fromImage(qimg)
        self.camera_view.setPixmap(pixmap.scaled(
            self.camera_view.width(), self.camera_view.height(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))

    def refresh_ui_stats(self, focus, fatigue, state, streak, current_time, dna_score):
        self.focus_gauge.update_value(focus)
        self.fatigue_gauge.update_value(fatigue)
        self.streak_chart.update_value(streak)
        self.state_label.setText(f"State: {state}")
        self.session_time_lbl.setText(f"SESSION TIME: {current_time}s")
        
        # DNA UI Color Logic
        color = "#00e5ff" if dna_score >= 80 else ("#ffa500" if dna_score >= 60 else "#ff4d4d")
        self.dna_label.setText(f"🧬 DNA Match: {dna_score}%")
        self.dna_label.setStyleSheet(f"font-size: 14px; color: {color}; font-weight: bold;")

    def display_warning(self, msg):
        self.system_warning_label.setText(msg)
        from PySide6.QtCore import QTimer
        QTimer.singleShot(WARNING_DISPLAY_TIME, lambda: self.system_warning_label.setText(""))

    def show_graph(self):
        if self.state.tracking_active:
            self.display_warning("Stop tracking first to view graph")
            return
        data = load_session(self.session_file)
        if not data:
            self.display_warning("No session data available")
            return
        plot_session(data)

    def toggle_wpm(self):
        if not self.state.tracking_active:
            self.display_warning("Start Tracking Session First!")
            self.wpm_toggle_btn.setChecked(False)
            return
            
        if self.wpm_toggle_btn.isChecked():
            self.wpm_toggle_btn.setText("Typing Speed Test: ON (Press ESC to End)")
            self.wpm_display_lbl.setText("WPM: 0.0")
            typing_sensor.start_wpm_test()
            self.setFocus() # Re-apply main window focus shield
        else:
            final_wpm = typing_sensor.get_wpm()
            typing_sensor.stop_wpm_test()
            self.wpm_toggle_btn.setText("Typing Speed Test: OFF")
            self.wpm_display_lbl.setText(f"Final Score: {final_wpm} WPM")
            self.setFocus()

    def refresh_wpm(self, wpm, is_finished):
        if is_finished:
            self.wpm_toggle_btn.setChecked(False)
            self.wpm_toggle_btn.setText("Typing Speed Test: OFF")
            self.wpm_display_lbl.setText(f"Final Score: {wpm} WPM")
        else:
            self.wpm_display_lbl.setText(f"Live WPM: {wpm}")

    def logout(self):
        logout_user(self.state)
        self.setCurrentIndex(0) 
        self.status_label.setText("STATUS: Idle")
        self.username_input.clear()
        self.password_input.clear()
        self.auth_msg.setText("")

if __name__ == "__main__":
    pass  # We use main.py to run the app now