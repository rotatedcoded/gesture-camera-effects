import time
from rectangle import Rectangle
from effect_manager import EffectManager


class RectangleManager:
    def __init__(self, max_rectangles=10):
        self.max_rectangles = max_rectangles
        self.rectangles = []  # List of Rectangle objects
        self.effect_manager = EffectManager()
        self.drawing = False
        self.start_point = None
        self.current_point = None
        self.lock_time = None
        self.animation_duration = 0.5  # seconds for lock animation
        self.effect_sequence = [
            ("Grayscale", (0, 255, 0)),      # Green
            ("Edge Detection", (0, 0, 255)), # Red
            ("Blur", (255, 0, 0)),           # Blue
            ("Color Inversion", (0, 255, 255)) # Yellow
        ]
        # For fist detection edge triggering
        self.previous_fist_state = {'left': False, 'right': False}

    def update(self, gestures):
        """
        Update rectangle state based on gestures.
        :param gestures: dict from GestureDetector.detect()
        """
        # Get fist states
        left_fist = gestures['left']['fist']
        right_fist = gestures['right']['fist']

        # Detect fist made (edge trigger)
        left_fist_made = (not self.previous_fist_state['left']) and left_fist
        right_fist_made = (not self.previous_fist_state['right']) and right_fist
        any_fist_made = left_fist_made or right_fist_made

        # Update previous fist state for next frame
        self.previous_fist_state['left'] = left_fist
        self.previous_fist_state['right'] = right_fist

        # Get pinch states
        both_hands_pinch = gestures.get('both_hands_pinch', False)

        # State machine logic
        if not self.drawing and both_hands_pinch:
            # Start drawing a new rectangle
            self._start_drawing(gestures)
        elif self.drawing and both_hands_pinch:
            # Update the rectangle while drawing
            self._update_drawing(gestures)
        elif self.drawing and not both_hands_pinch:
            # Pinch released - lock the rectangle
            self._lock_rectangle()
        elif any_fist_made and not self.drawing:
            # Closed fist made - delete last rectangle (undo)
            self._undo_last_rectangle()

        # Update lock animation if needed
        self._update_lock_animation()

    def _start_drawing(self, gestures):
        """Start drawing a new rectangle."""
        if len(self.rectangles) >= self.max_rectangles:
            print(f"Maximum number of rectangles ({self.max_rectangles}) reached.")
            return

        # Get index finger tips for both hands
        left_index_tip = gestures['left']['index_tip']
        right_index_tip = gestures['right']['index_tip']

        if left_index_tip is None or right_index_tip is None:
            print("Could not detect both index fingers")
            return

        # Convert to normalized points
        start_norm = (left_index_tip.x, left_index_tip.y)
        end_norm = (right_index_tip.x, right_index_tip.y)

        # Determine effect type based on sequence
        effect_index = len(self.rectangles) % len(self.effect_sequence)
        effect_name, color = self.effect_sequence[effect_index]

        # Create a temporary rectangle
        rect = Rectangle(start_norm, end_norm, effect_index, effect_name, color)
        rect.set_temp(True)
        self.rectangles.append(rect)
        self.drawing = True
        self.start_point = start_norm
        self.current_point = end_norm

    def _update_drawing(self, gestures):
        """Update the rectangle being drawn."""
        if not self.rectangles:
            return

        # Get the last rectangle (the one being drawn)
        rect = self.rectangles[-1]
        if not rect.is_temp:
            return

        # Get index finger tips for both hands
        left_index_tip = gestures['left']['index_tip']
        right_index_tip = gestures['right']['index_tip']

        if left_index_tip is None or right_index_tip is None:
            return

        # Update the rectangle points
        # According to spec: rectangle diagonal uses left index and right index
        start_norm = (left_index_tip.x, left_index_tip.y)
        end_norm = (right_index_tip.x, right_index_tip.y)

        rect.start_point = start_norm
        rect.end_point = end_norm
        self.start_point = start_norm
        self.current_point = end_norm

    def _lock_rectangle(self):
        """Lock the current rectangle and stop drawing."""
        if not self.rectangles or not self.drawing:
            return

        rect = self.rectangles[-1]
        if rect.is_temp:
            rect.lock()
            rect.set_temp(False)
            self.drawing = False
            self.lock_time = time.time()
            print(f"Rectangle locked with effect: {rect.effect_name}")

    def _undo_last_rectangle(self):
        """Delete the last rectangle (undo)."""
        if not self.rectangles:
            print("No rectangles to delete.")
            return

        # Remove the last rectangle
        removed = self.rectangles.pop()
        print(f"Undo: Removed rectangle with effect {removed.effect_name}")

    def _update_lock_animation(self):
        """Update lock animation (e.g., brief flash)."""
        if self.lock_time is None:
            return

        elapsed = time.time() - self.lock_time
        if elapsed > self.animation_duration:
            self.lock_time = None

    def get_rectangles(self):
        """Get the list of rectangles."""
        return self.rectangles

    def get_locked_rectangles(self):
        """Get only the locked rectangles."""
        return [rect for rect in self.rectangles if rect.is_locked]

    def get_temp_rectangle(self):
        """Get the rectangle currently being drawn (if any)."""
        for rect in reversed(self.rectangles):
            if rect.is_temp:
                return rect
        return None

    def clear_all(self):
        """Remove all rectangles."""
        self.rectangles.clear()
        self.drawing = False
        self.start_point = None
        self.current_point = None
        self.lock_time = None
        print("All rectangles cleared.")

    def get_effect_manager(self):
        """Get the effect manager."""
        return self.effect_manager