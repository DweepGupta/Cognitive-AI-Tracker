def is_same_face(prev, current):
    if prev is None or current is None:
        return False

    px, py, pw, ph = prev
    cx, cy, cw, ch = current

    # Calculate the coordinates of the intersection rectangle
    x_left = max(px, cx)
    y_top = max(py, cy)
    x_right = min(px + pw, cx + cw)
    y_bottom = min(py + ph, cy + ch)

    # If the edges don't overlap, intersection is 0
    if x_right < x_left or y_bottom < y_top:
        return False

    intersection_area = (x_right - x_left) * (y_bottom - y_top)
    
    prev_area = pw * ph
    curr_area = cw * ch
    
    union_area = prev_area + curr_area - intersection_area

    # IoU ratio (0.0 to 1.0)
    iou = intersection_area / union_area

    # This allows the user to lean in, lean back, or shift in their chair safely
    return iou > 0.40