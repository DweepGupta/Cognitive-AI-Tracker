def is_using_phone(landmarks):
    # Get key points of the face
    nose = landmarks.landmark[1]
    chin = landmarks.landmark[152]
    top_of_head = landmarks.landmark[10]
    
    # Calculate total face height vs the nose-to-chin distance
    face_height = chin.y - top_of_head.y
    nose_to_chin = chin.y - nose.y
    
    # Avoid division by zero
    if face_height == 0:
        return False
        
    ratio = nose_to_chin / face_height
     
    # When looking down at a phone, the chin tucks, and the ratio drops sharply.
    if ratio < 0.28:
        return True
        
    return False