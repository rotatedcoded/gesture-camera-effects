import cv2
import numpy as np


class EffectManager:
    def __init__(self):
        # Effect types: 0=Grayscale, 1=Edge Detection, 2=Blur, 3=Color Inversion
        pass

    def apply_effects(self, frame, locked_rectangles):
        """
        Apply effects to the frame for all locked rectangles.
        Later rectangles (higher index) will appear on top of earlier ones.
        :param frame: the input frame (BGR)
        :param locked_rectangles: list of Rectangle objects that are locked
        :return: the frame with effects applied
        """
        if not locked_rectangles:
            return frame

        output = frame.copy()
        height, width = frame.shape[:2]

        for rect in locked_rectangles:
            if not rect.is_locked:
                continue

            # Get the rectangle coordinates in pixels
            x1, y1, x2, y2 = rect.get_points(width, height)
            # Ensure coordinates are within the frame
            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(width, x2)
            y2 = min(height, y2)

            if x1 >= x2 or y1 >= y2:
                continue  # Invalid rectangle

            # Extract the region of interest
            roi = output[y1:y2, x1:x2]
            # Apply the effect
            effected_roi = self._apply_effect(roi, rect.effect_type)
            # Put the effected region back
            output[y1:y2, x1:x2] = effected_roi

        return output

    def _apply_effect(self, roi, effect_type):
        """
        Apply the specified effect to the region of interest.
        :param roi: the region of interest (BGR image)
        :param effect_type: integer 0-3
        :return: the effected region (BGR image)
        """
        if effect_type == 0:  # Grayscale
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        elif effect_type == 1:  # Edge Detection
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        elif effect_type == 2:  # Blur
            return cv2.GaussianBlur(roi, (15, 15), 0)
        elif effect_type == 3:  # Color Inversion
            return cv2.bitwise_not(roi)
        else:
            # Default: return original
            return roi