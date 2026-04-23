class SystemState:
    def __init__(self):
        self.logged_in = False
        self.current_user = None
        self.tracking_active = False

        # Tracking
        self.user_face_box = None

        # AI states
        self.focus_score = 0
        self.fatigue_score = 0
        self.current_state = "Idle"
        self.warning_count = 0
        self.last_warning_time = 0
        self.yawn_start = None
        
        # Biometrics
        self.dna_baseline = None
        self.dna_score = 100