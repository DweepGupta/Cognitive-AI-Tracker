import sounddevice as sd
import numpy as np

_is_speaking_flag = False
_ambient_noise = 1.0  # Start with a low baseline
_stream = None

def audio_callback(indata, frames, time_info, status):
    global _is_speaking_flag, _ambient_noise
    
    # Calculate current volume
    volume = np.linalg.norm(indata)
    
    # Smoothly update the ambient noise baseline (Exponential Moving Average)
    # This slowly learns the "quiet" sound of the room
    if volume < _ambient_noise * 2:
        _ambient_noise = (_ambient_noise * 0.99) + (volume * 0.01)

    # Speaking is triggered only if volume is 3x louder than the room's baseline
    # Also ensure a minimum threshold (e.g., 2.0) so breathing doesn't trigger it
    _is_speaking_flag = volume > max(2.0, _ambient_noise * 3.0)

try:
    _stream = sd.InputStream(samplerate=16000, channels=1, callback=audio_callback)
    _stream.start()
except:
    pass

def is_speaking():
    return _is_speaking_flag