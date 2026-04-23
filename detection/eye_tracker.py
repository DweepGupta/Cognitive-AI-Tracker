import math

def get_distance(p1, p2):
    """Calculates the distance between two facial landmarks."""
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

def is_looking_forward(landmarks):
    # --- 1. EYELID SENSOR (Eye Aspect Ratio - EAR) ---
    # Left eye vertical (159 to 145) & horizontal (33 to 133)
    left_v = get_distance(landmarks.landmark[159], landmarks.landmark[145])
    left_h = get_distance(landmarks.landmark[33], landmarks.landmark[133])
    left_ear = left_v / left_h if left_h > 0 else 0

    # Right eye vertical (386 to 374) & horizontal (362 to 263)
    right_v = get_distance(landmarks.landmark[386], landmarks.landmark[374])
    right_h = get_distance(landmarks.landmark[362], landmarks.landmark[263])
    right_ear = right_v / right_h if right_h > 0 else 0

    avg_ear = (left_ear + right_ear) / 2.0

    # If EAR drops below 0.20, eyes are closed (Sleeping/Blinking heavily)
    if avg_ear < 0.20:
        return False 

    # --- 2. GAZE SENSOR (Head Pose) ---
    # Nose tip (1) compared to sides of the face (234, 454)
    nose = landmarks.landmark[1]
    left_cheek = landmarks.landmark[234]
    right_cheek = landmarks.landmark[454]
    
    dist_left = get_distance(nose, left_cheek)
    dist_right = get_distance(nose, right_cheek)
    
    # Prevent division by zero
    if dist_right == 0: 
        return False
        
    ratio = dist_left / dist_right
    
    # If the ratio is heavily skewed, the head is turned left or right
    if ratio < 0.55 or ratio > 1.8:  
        return False

    return True