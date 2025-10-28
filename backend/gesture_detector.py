# backend/gesture_detector.py
import cv2
import mediapipe as mp
import numpy as np
import socket
import time

# ---- Socket (server) setup ----
HOST = 'localhost'
PORT = 9999

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(1)
print(f"🔹 Python server listening on {HOST}:{PORT} — waiting for Java to connect...")
conn, addr = server_socket.accept()
print("✅ Java frontend connected from:", addr)

# ---- MediaPipe init ----
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ---- Webcam init ----
cap = cv2.VideoCapture(0)
cap.set(3, 640)  # width
cap.set(4, 480)  # height
print("Press 'q' in the video window to quit")

def send_gesture(name):
    """Send a newline-terminated gesture string to Java."""
    try:
        msg = (name + "\n").encode()
        conn.sendall(msg)
        # optional local print
        print(f"➡️ Sent: {name}")
    except Exception as e:
        print("⚠️ Failed to send gesture:", e)

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Camera read failed")
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        gesture_sent = False
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Simple pinch detection (thumb tip (4) & index tip (8))
                thumb_tip = hand_landmarks.landmark[4]
                index_tip = hand_landmarks.landmark[8]
                dist = np.linalg.norm(np.array([thumb_tip.x, thumb_tip.y]) - np.array([index_tip.x, index_tip.y]))

                # thresholds may need tuning for your camera/resolution
                if dist < 0.05:
                    send_gesture("CLICK")
                    gesture_sent = True
                else:
                    # you can send frequent MOVE messages or throttle them
                    send_gesture("MOVE")
                    gesture_sent = True

        # optionally show text when no hand
        if not gesture_sent:
            # you can send "NO_HAND" if you need it
            pass

        cv2.imshow("Gesture Detection (Press q to quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            send_gesture("EXIT")
            break

finally:
    cap.release()
    conn.close()
    server_socket.close()
    cv2.destroyAllWindows()
    print("Python server shut down.")
