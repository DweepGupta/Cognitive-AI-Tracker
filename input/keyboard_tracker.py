import time
from pynput import keyboard

class TypingTracker:
    def __init__(self):
        self.key_press_times = {}
        self.dwell_times = []
        self.flight_times = []
        self.last_release_time = None
        self.listener = None
        self.is_tracking = False
        
        # WPM Speed Test Variables
        self.wpm_active = False
        self.char_count = 0
        self.wpm_start_time = None
        self.wpm_finished = False

    def start_wpm_test(self):
        self.wpm_active = True
        self.wpm_finished = False
        self.char_count = 0
        self.wpm_start_time = time.perf_counter()

    def stop_wpm_test(self):
        self.wpm_active = False

    def get_wpm(self):
        if not self.wpm_start_time or self.char_count == 0: 
            return 0.0
        elapsed_minutes = (time.perf_counter() - self.wpm_start_time) / 60.0
        if elapsed_minutes == 0: 
            return 0.0
        # Standard WPM formula: (Characters / 5) / Time in Minutes
        return round((self.char_count / 5.0) / elapsed_minutes, 1)

    def on_press(self, key):
        if not self.is_tracking: return
        current_time = time.perf_counter()

        # WPM ESC Key & Counting Logic
        if self.wpm_active:
            if key == keyboard.Key.esc:
                self.wpm_active = False
                self.wpm_finished = True
                return # Skip logging the ESC key in DNA
            
            # Count standard characters, spaces, and backspaces for WPM
            if hasattr(key, 'char') and key.char is not None:
                self.char_count += 1
            elif key in [keyboard.Key.space, keyboard.Key.enter, keyboard.Key.backspace]:
                self.char_count += 1
        
        # EXISTING DNA LOGIC
        if self.last_release_time is not None:
            flight_time = current_time - self.last_release_time
            if flight_time < 2.0:
                self.flight_times.append(flight_time)
        
        try:
            key_char = key.char
        except AttributeError:
            key_char = str(key)
            
        self.key_press_times[key_char] = current_time

    def on_release(self, key):
        if not self.is_tracking: return
        current_time = time.perf_counter()
        self.last_release_time = current_time
        
        try:
            key_char = key.char
        except AttributeError:
            key_char = str(key)
        
        if key_char in self.key_press_times:
            dwell_time = current_time - self.key_press_times[key_char]
            if dwell_time < 1.0: 
                self.dwell_times.append(dwell_time)
            del self.key_press_times[key_char] 
            
    def start(self):
        self.is_tracking = True
        self.key_press_times.clear()
        self.dwell_times.clear()
        self.flight_times.clear()
        self.last_release_time = None
        self.wpm_active = False
        
        if self.listener is None:
            self.listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
            self.listener.start()

    def stop(self):
        self.is_tracking = False
        self.wpm_active = False
        if self.listener is not None:
            self.listener.stop()
            self.listener = None
            
    def get_current_rhythm(self):
        avg_dwell = sum(self.dwell_times) / len(self.dwell_times) if self.dwell_times else 0
        avg_flight = sum(self.flight_times) / len(self.flight_times) if self.flight_times else 0
        
        if len(self.dwell_times) > 100: self.dwell_times = self.dwell_times[-50:]
        if len(self.flight_times) > 100: self.flight_times = self.flight_times[-50:]
            
        return {"dwell": avg_dwell, "flight": avg_flight}

# Create a global instance
typing_sensor = TypingTracker()