import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import time
import numpy as np
import cv2


class HandTracker:
    def __init__(self, max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.5):
        # Initialize the hand landmarker
        base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_tracking_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.timestamp = 0

        # We'll define helper classes to mimic the old Mediapipe solution's output
        class NormalizedLandmark:
            def __init__(self, x, y, z):
                self.x = x
                self.y = y
                self.z = z

        class NormalizedLandmarkList:
            def __init__(self):
                self.landmark = []

        class Classification:
            def __init__(self, label, score):
                self.label = label
                self.score = score

        self.NormalizedLandmark = NormalizedLandmark
        self.NormalizedLandmarkList = NormalizedLandmarkList
        self.Classification = Classification

    def process(self, frame):
        # Convert the frame to RGB as required by MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Update timestamp
        self.timestamp = int(time.time() * 1000)

        # Detect hand landmarks
        detection_result = self.detector.detect_for_video(mp_image, self.timestamp)

        # Convert detection_result to the format expected by the rest of the code
        # We'll create an object that mimics the old mp.solutions.hands.Hands output
        results = type('results', (), {})()
        results.multi_hand_landmarks = []
        results.multi_handedness = []

        if detection_result.hand_landmarks:
            for hand_landmarks in detection_result.hand_landmarks:
                # Create a NormalizedLandmarkList for this hand
                landmark_list = self.NormalizedLandmarkList()
                for landmark in hand_landmarks:
                    landmark_list.landmark.append(
                        self.NormalizedLandmark(landmark.x, landmark.y, landmark.z)
                    )
                results.multi_hand_landmarks.append(landmark_list)

                # Handle handedness
                handedness_list = []
                if detection_result.handedness and len(detection_result.handedness) > len(results.multi_handedness):
                    handedness_info = detection_result.handedness[len(results.multi_handedness)]
                    if handedness_info:
                        # Take the first category (should be only one)
                        category = handedness_info[0]
                        handedness_obj = self.Classification(category.category_name, category.score)
                        handedness_list.append(handedness_obj)
                results.multi_handedness.append(handedness_list)

        return results

    def draw_landmarks(self, frame, hand_landmarks):
        if hand_landmarks:
            for hand_lms in hand_landmarks.multi_hand_landmarks:
                for idx, landmark in enumerate(hand_lms.landmark):
                    h, w, _ = frame.shape
                    cx, cy = int(landmark.x * w), int(landmark.y * h)
                    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)
                for connection in mp.solutions.hands.HAND_CONNECTIONS:
                    start_idx, end_idx = connection
                    start_point = hand_landmarks.landmark[start_idx]
                    end_point = hand_landmarks.landmark[end_idx]
                    x1 = int(start_point.x * w)
                    y1 = int(start_point.y * h)
                    x2 = int(end_point.x * w)
                    y2 = int(end_point.y * h)
                    cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
        return frame

    def release(self):
        self.detector.close()