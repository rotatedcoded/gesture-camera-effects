import cv2


class Camera:
    def __init__(self, width=640, height=480):
        self.width = width
        self.height = height
        self.cap = None
        self.is_opened = False

    def open(self):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.is_opened = self.cap.isOpened()
        if not self.is_opened:
            print("Error: Could not open webcam")
        return self.is_opened

    def read(self):
        if not self.is_opened:
            return None
        ret, frame = self.cap.read()
        if not ret:
            print("Warning: Empty frame received")
            return None
        return frame

    def release(self):
        if self.cap is not None:
            self.cap.release()
        self.is_opened = False