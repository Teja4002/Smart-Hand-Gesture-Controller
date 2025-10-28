# gesture_control. 
import mediapipe as mp
import pyautogui
import time
import math

class HandGestureController:
    def __init__(self, cam_width=1470, cam_height=956, smooth_factor=0.2):
        # Camera and screen
        self.cam_w, self.cam_h = cam_width, cam_height
        self.screen_w, self.screen_h = pyautogui.size()
        self.smooth_factor = smooth_factor
        self.prev_x, self.prev_y = 0, 0
        self.hand_visible = False

        # Drag & click
        self.dragging = False
        self.last_click_time = 0
        self.click_delay = 0.5

        # Slide gestures
        self.last_slide_time = 0
        self.slide_delay = 0.7

        # MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

        # Webcam
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, self.cam_w)
        self.cap.set(4, self.cam_h)

    def update_cursor(self, x_norm, y_norm):
        # Map normalized coordinates to screen
        screen_x = x_norm * self.screen_w
        screen_y = y_norm * self.screen_h

        # Initialize cursor if hand just appeared
        if not self.hand_visible:
            self.prev_x, self.prev_y = screen_x, screen_y
            self.hand_visible = True

        # Smooth cursor movement
        screen_x = self.prev_x + (screen_x - self.prev_x) * self.smooth_factor
        screen_y = self.prev_y + (screen_y - self.prev_y) * self.smooth_factor
        self.prev_x, self.prev_y = screen_x, screen_y

        pyautogui.moveTo(int(screen_x), int(screen_y))

    def handle_drag(self, dist_index_thumb):
        if dist_index_thumb < 0.05 and not self.dragging:
            pyautogui.mouseDown()
            self.dragging = True
            return "Dragging"
        elif dist_index_thumb >= 0.05 and self.dragging:
            pyautogui.mouseUp()
            self.dragging = False
        return None

    def handle_click(self, dist_index_thumb):
        if dist_index_thumb < 0.03 and time.time() - self.last_click_time > self.click_delay:
            pyautogui.click()
            self.last_click_time = time.time()
            return "Click"
        return None

    def handle_slide(self, dist_middle_thumb, dist_ring_thumb):
        current_time = time.time()
        action = None
        if dist_middle_thumb < 0.05 and current_time - self.last_slide_time > self.slide_delay:
            pyautogui.press('left')
            self.last_slide_time = current_time
            action = "Previous Slide"
        elif dist_ring_thumb < 0.05 and current_time - self.last_slide_time > self.slide_delay:
            pyautogui.press('right')
            self.last_slide_time = current_time
            action = "Next Slide"
        return action

    def run(self):
        print("✅ Gesture Control Started! Press 'q' to quit.")
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb)

            feedback_text = ""

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

                    # Finger landmarks
                    index_tip = hand_landmarks.landmark[8]
                    middle_tip = hand_landmarks.landmark[12]
                    ring_tip = hand_landmarks.landmark[16]
                    thumb_tip = hand_landmarks.landmark[4]

                    # Update cursor
                    self.update_cursor(index_tip.x, index_tip.y)

                    # Compute distances for gestures
                    dist_index_thumb = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
                    dist_middle_thumb = math.hypot(thumb_tip.x - middle_tip.x, thumb_tip.y - middle_tip.y)
                    dist_ring_thumb = math.hypot(thumb_tip.x - ring_tip.x, thumb_tip.y - ring_tip.y)

                    # Handle gestures
                    drag_feedback = self.handle_drag(dist_index_thumb)
                    click_feedback = self.handle_click(dist_index_thumb)
                    slide_feedback = self.handle_slide(dist_middle_thumb, dist_ring_thumb)

                    for f in [drag_feedback, click_feedback, slide_feedback]:
                        if f:
                            feedback_text = f
                            break  # show only one feedback at a time

            else:
                self.hand_visible = False

            # Show feedback on screen
            if feedback_text:
                cv2.putText(frame, feedback_text, (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow("Smart Hand Gesture Controller", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.cap.release()
        cv2.destroyAllWindows()
        print("👋 Exited Gesture Control.")


if __name__ == "__main__":
    controller = HandGestureController()
    controller.run()
