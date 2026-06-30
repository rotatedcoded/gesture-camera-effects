import numpy as np


class GestureDetector:
    def __init__(self, pinch_threshold=0.05, fist_threshold=0.07):
        self.pinch_threshold = pinch_threshold  # Normalized distance threshold for pinch
        self.fist_threshold = fist_threshold    # Normalized distance threshold for fist
        self.pinch_state = {
            'left': False,
            'right': False
        }
        self.fist_state = {
            'left': False,
            'right': False
        }
        self.previous_pinch_state = {
            'left': False,
            'right': False
        }
        self.previous_fist_state = {
            'left': False,
            'right': False
        }

    def detect(self, hand_landmarks):
        """
        Detect gestures for both hands.
        Returns a dictionary with gesture states for each hand and overall gestures.
        """
        # Initialize default states
        gestures = {
            'left': {
                'pinch': False,
                'fist': False,
                'index_tip': None,
                'thumb_tip': None
            },
            'right': {
                'pinch': False,
                'fist': False,
                'index_tip': None,
                'thumb_tip': None
            }
        }

        if not hand_landmarks or not hand_landmarks.multi_hand_landmarks:
            self._update_previous_pinch_state(False, False)
            self._update_previous_fist_state(False, False)
            return gestures

        # Process each detected hand
        for hand_idx, hand_landmark in enumerate(hand_landmarks.multi_hand_landmarks):
            # Get handedness (left or right)
            handedness_obj = hand_landmarks.multi_handedness[hand_idx][0]
            handedness = handedness_obj.label.lower()
            if handedness not in ['left', 'right']:
                # Skip if not left or right (shouldn't happen)
                continue

            # Get thumb tip (landmark 4) and index finger tip (landmark 8)
            thumb_tip = hand_landmark.landmark[4]
            index_tip = hand_landmark.landmark[8]
            pinky_tip = hand_landmark.landmark[20]

            # Store tips for rectangle drawing
            gestures[handedness]['index_tip'] = index_tip
            gestures[handedness]['thumb_tip'] = thumb_tip

            # Calculate normalized distance between thumb and index finger (for pinch)
            pinch_distance = np.sqrt(
                (thumb_tip.x - index_tip.x) ** 2 +
                (thumb_tip.y - index_tip.y) ** 2 +
                (thumb_tip.z - index_tip.z) ** 2
            )

            # Calculate normalized distance between thumb and pinky (for fist)
            fist_distance = np.sqrt(
                (thumb_tip.x - pinky_tip.x) ** 2 +
                (thumb_tip.y - pinky_tip.y) ** 2 +
                (thumb_tip.z - pinky_tip.z) ** 2
            )

            # Determine pinch state
            is_pinching = pinch_distance < self.pinch_threshold
            gestures[handedness]['pinch'] = is_pinching

            # Determine fist state: both thumb-index and thumb-pinky close
            is_fist = (pinch_distance < self.fist_threshold) and (fist_distance < self.fist_threshold)
            gestures[handedness]['fist'] = is_fist

            # Update state trackers
            self.pinch_state[handedness] = is_pinching
            self.fist_state[handedness] = is_fist

        # Update pinch state for edge detection (release detection)
        left_pinching = gestures['left']['pinch'] if hand_landmarks.multi_hand_landmarks else False
        right_pinching = gestures['right']['pinch'] if hand_landmarks.multi_hand_landmarks else False

        # Update fist state for edge detection
        left_fist = gestures['left']['fist'] if hand_landmarks.multi_hand_landmarks else False
        right_fist = gestures['right']['fist'] if hand_landmarks.multi_hand_landmarks else False

        # Only consider pinch state if both hands are detected
        both_hands_detected = len(hand_landmarks.multi_hand_landmarks) == 2

        # Update previous states
        self._update_previous_pinch_state(left_pinching, right_pinching)
        self._update_previous_fist_state(left_fist, right_fist)

        # Add overall gesture states
        gestures['both_hands_pinch'] = self.pinch_state['left'] and self.pinch_state['right']
        gestures['left_fist'] = self.fist_state['left']
        gestures['right_fist'] = self.fist_state['right']
        gestures['any_fist'] = self.fist_state['left'] or self.fist_state['right']

        return gestures

    def _update_previous_pinch_state(self, left_pinching, right_pinching):
        self.previous_pinch_state['left'] = left_pinching
        self.previous_pinch_state['right'] = right_pinching

    def _update_previous_fist_state(self, left_fist, right_fist):
        self.previous_fist_state['left'] = left_fist
        self.previous_fist_state['right'] = right_fist

    def is_pinch_released(self, hand):
        """Return True if pinch was just released for the given hand."""
        return (self.previous_pinch_state[hand] == True and
                self.pinch_state[hand] == False)

    def is_pinch_started(self, hand):
        """Return True if pinch was just started for the given hand."""
        return (self.previous_pinch_state[hand] == False and
                self.pinch_state[hand] == True)

    def is_fist_made(self, hand):
        """Return True if fist was just made for the given hand."""
        return (self.previous_fist_state[hand] == False and
                self.fist_state[hand] == True)

    def is_fist_released(self, hand):
        """Return True if fist was just released for the given hand."""
        return (self.previous_fist_state[hand] == True and
                self.fist_state[hand] == False)

    def reset(self):
        self.pinch_state = {'left': False, 'right': False}
        self.fist_state = {'left': False, 'right': False}
        self.previous_pinch_state = {'left': False, 'right': False}
        self.previous_fist_state = {'left': False, 'right': False}