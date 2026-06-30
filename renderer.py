import cv2
import numpy as np


class Renderer:
    def __init__(self):
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.font_scale = 0.5
        self.font_thickness = 1
        self.text_color = (255, 255, 255)  # White
        self.bg_color = (0, 0, 0)          # Black for text background

    def render(self, frame, hand_landmarks, temp_rectangle, locked_rectangles):
        """
        Render the frame with all overlays.
        :param frame: the input frame (BGR)
        :param hand_landmarks: MediaPipe hands results (for drawing landmarks)
        :param temp_rectangle: the Rectangle object being drawn (or None)
        :param locked_rectangles: list of locked Rectangle objects
        :return: the rendered frame (BGR)
        """
        # Start with a copy of the frame
        output = frame.copy()

        # Draw the temporary rectangle (being drawn)
        if temp_rectangle and not temp_rectangle.is_locked:
            temp_rectangle.draw_temp(output, output.shape[1], output.shape[0])

        # Draw locked rectangles
        for rect in locked_rectangles:
            if rect.is_locked:
                rect.draw_locked(output, output.shape[1], output.shape[0])

        # Draw instructions
        self._draw_instructions(output)

        return output

    def _draw_instructions(self, frame):
        """Draw instructions on the frame."""
        h, w = frame.shape[:2]
        # Semi-transparent background for text
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 80), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        lines = [
            "Controls:",
            "Pinch both hands: Create/resize rectangle",
            "Release pinch: Lock rectangle and apply effect",
            "Closed fist: Undo last rectangle",
            "R: Clear all rectangles",
            "S: Save screenshot",
            "Q: Quit"
        ]

        y_offset = 20
        for line in lines:
            cv2.putText(frame, line, (10, y_offset), self.font, self.font_scale,
                        self.text_color, self.font_thickness, cv2.LINE_AA)
            y_offset += 20