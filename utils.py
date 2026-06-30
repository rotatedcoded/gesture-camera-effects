import time
import cv2


class FPS:
    def __init__(self):
        self._start = None
        self._num_frames = 0
        self._fps = 0.0

    def start(self):
        self._start = time.time()
        self._num_frames = 0

    def update(self):
        self._num_frames += 1
        if self._num_frames == 1:
            self._start = time.time()
        else:
            elapsed = time.time() - self._start
            if elapsed > 0:
                self._fps = self._num_frames / elapsed
        return self._fps

    def get_timestamp(self):
        return int(time.time() * 1000)


def draw_fps(frame, fps):
    """Draw FPS on the frame."""
    fps_text = f"FPS: {fps:.1f}"
    cv2.putText(frame, fps_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)