import sys
import time
import cv2
from camera import Camera
from hand_tracker import HandTracker
from gesture_detector import GestureDetector
from rectangle_manager import RectangleManager
from effect_manager import EffectManager
from renderer import Renderer
from utils import FPS, draw_fps


def main():
    print("MAIN STARTED")
    sys.stdout.flush()
    # Initialize components
    camera = Camera()
    hand_tracker = HandTracker()
    gesture_detector = GestureDetector()
    rectangle_manager = RectangleManager()
    effect_manager = EffectManager()
    renderer = Renderer()
    fps_counter = FPS()

    # Open camera
    if not camera.open():
        print("Failed to open camera")
        return

    print("Starting Interactive Gesture Rectangle Camera...")
    sys.stdout.flush()
    print("Controls:")
    print("  - Pinch with both hands to create/resize rectangle")
    print("  - Release pinch to lock rectangle and apply effect")
    print("  - Closed fist to delete last rectangle (undo)")
    print("  - 'R' to clear all rectangles")
    print("  - 'S' to save screenshot")
    print("  - 'Q' to quit")
    sys.stdout.flush()

    while True:
        # Capture frame
        frame = camera.read()
        if frame is None:
            print("Failed to capture frame")
            break

        # Flip frame horizontally for natural interaction
        frame = cv2.flip(frame, 1)

        # Process hand tracking
        hand_landmarks = hand_tracker.process(frame)

        # Detect gestures
        gestures = gesture_detector.detect(hand_landmarks)

        # Update rectangle manager based on gestures
        rectangle_manager.update(gestures)

        # Get locked rectangles
        locked_rectangles = rectangle_manager.get_locked_rectangles()

        # Apply effects to the frame (based on locked rectangles)
        effected_frame = effect_manager.apply_effects(frame, locked_rectangles)

        # Render the frame (with effects applied) and draw UI
        output_frame = renderer.render(
            effected_frame,
            hand_landmarks,
            rectangle_manager.get_temp_rectangle(),
            locked_rectangles
        )

        # Draw FPS
        fps = fps_counter.update()
        draw_fps(output_frame, fps)

        # Display the frame
        cv2.imshow('Gesture Camera Effects', output_frame)

        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == ord('Q'):
            break
        elif key == ord('r') or key == ord('R'):
            rectangle_manager.clear_all()
        elif key == ord('s') or key == ord('S'):
            screenshot_path = f"screenshot_{fps_counter.get_timestamp()}.png"
            cv2.imwrite(screenshot_path, output_frame)
            print(f"Screenshot saved: {screenshot_path}")

    # Cleanup
    camera.release()
    hand_tracker.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()