import cv2


def calibrate_user_face():
    cap = cv2.VideoCapture(0)

    print("Adjust your face and press ENTER")

    face_box = None

    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)
            face_box = (x, y, w, h)

        cv2.putText(frame, "Press ENTER to lock face", (20,30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

        cv2.imshow("Calibration", frame)

        if cv2.waitKey(1) & 0xFF == 13:  # Enter key at login
            break
    cap.release()
    cv2.destroyAllWindows()

    if face_box is None:
            print("No face detected, retrying...")
            return calibrate_user_face()

    return face_box