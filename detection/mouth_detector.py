import time

def detect_yawn(landmarks, state):
    top_lip = landmarks.landmark[13]
    bottom_lip = landmarks.landmark[14]

    distance = abs(top_lip.y - bottom_lip.y)

    # Lowered to 0.035 to catch small mouth openings and subtle yawns
    if distance > 0.035: 
        if getattr(state, "yawn_start", None) is None:
            state.yawn_start = time.time()
        elif time.time() - state.yawn_start > 1.0:
            return True
    else:
        state.yawn_start = None

    return False