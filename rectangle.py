import numpy as np
import cv2


class Rectangle:
    def __init__(self, start_point, end_point, effect_type, effect_name, color):
        """
        Initialize a rectangle.
        :param start_point: (x, y) in normalized coordinates (0-1)
        :param end_point: (x, y) in normalized coordinates (0-1)
        :param effect_type: integer 0-3
        :param effect_name: string name of the effect
        :param color: BGR color tuple for the rectangle border
        """
        self.start_point = start_point  # Normalized (x, y)
        self.end_point = end_point      # Normalized (x, y)
        self.effect_type = effect_type
        self.effect_name = effect_name
        self.color = color
        self.is_locked = False
        self.is_temp = False  # True while being drawn

    def set_temp(self, is_temp):
        """Set whether this rectangle is temporary (being drawn)."""
        self.is_temp = is_temp

    def lock(self):
        """Lock the rectangle (stop drawing)."""
        self.is_locked = True
        self.is_temp = False

    def get_points(self, width, height):
        """
        Get the pixel coordinates of the rectangle.
        Returns (x1, y1, x2, y2) where (x1, y1) is top-left and (x2, y2) is bottom-right.
        """
        x1 = int(self.start_point[0] * width)
        y1 = int(self.start_point[1] * height)
        x2 = int(self.end_point[0] * width)
        y2 = int(self.end_point[1] * height)

        # Ensure top-left and bottom-right
        x1, x2 = min(x1, x2), max(x1, x2)
        y1, y2 = min(y1, y2), max(y1, y2)

        return x1, y1, x2, y2

    def contains_point(self, point, width, height):
        """
        Check if a point (in normalized coordinates) is inside the rectangle.
        """
        x, y = point
        x1, y1, x2, y2 = self.get_points(width, height)
        px = int(x * width)
        py = int(y * height)
        return x1 <= px <= x2 and y1 <= py <= y2

    def update_end_point(self, end_point):
        """Update the end point while drawing."""
        self.end_point = end_point

    def draw_temp(self, frame, width, height):
        """Draw the temporary rectangle (while drawing)."""
        if not self.is_temp:
            return

        x1, y1, x2, y2 = self.get_points(width, height)
        # Draw a dashed line effect for the temporary rectangle
        self._draw_dashed_rectangle(frame, (x1, y1), (x2, y2), self.color, 2)
        # Draw effect name
        label = self.effect_name
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
        # Background for text
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10),
                      (x1 + label_size[0], y1), self.color, -1)
        cv2.putText(frame, label, (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

    def draw_locked(self, frame, width, height):
        """Draw the locked rectangle."""
        if not self.is_locked:
            return

        x1, y1, x2, y2 = self.get_points(width, height)
        # Draw solid rectangle
        cv2.rectangle(frame, (x1, y1), (x2, y2), self.color, 2)
        # Draw effect name
        label = self.effect_name
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
        # Background for text
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10),
                      (x1 + label_size[0], y1), self.color, -1)
        cv2.putText(frame, label, (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

    def _draw_dashed_rectangle(self, img, pt1, pt2, color, thickness, dash_length=10):
        """Draw a dashed rectangle."""
        x1, y1 = pt1
        x2, y2 = pt2

        # Top edge
        for x in range(x1, x2, dash_length * 2):
            cv2.line(img, (x, y1), (min(x + dash_length, x2), y1), color, thickness)
        # Bottom edge
        for x in range(x1, x2, dash_length * 2):
            cv2.line(img, (x, y2), (min(x + dash_length, x2), y2), color, thickness)
        # Left edge
        for y in range(y1, y2, dash_length * 2):
            cv2.line(img, (x1, y), (x1, min(y + dash_length, y2)), color, thickness)
        # Right edge
        for y in range(y1, y2, dash_length * 2):
            cv2.line(img, (x2, y), (x2, min(y + dash_length, y2)), color, thickness)