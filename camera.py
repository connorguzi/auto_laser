from picamera2 import Picamera2
import cv2
import numpy as np
import time

WIDTH = 1640
HEIGHT = 1232

def init_camera():
    picam2 = Picamera2()

    config = picam2.create_preview_configuration(
        # main={"size": (640, 480), "format": "RGB888"}
        main={"size": (WIDTH, HEIGHT), "format": "RGB888"}
    )
    picam2.set_controls({
    "AeEnable": False,
    "AwbEnable": False,
    "ExposureTime": 2000,      # microseconds (try 500–5000)
    "AnalogueGain": 1.0        # try 1.0–4.0
    })
    picam2.configure(config)

    picam2.start()
    return picam2


def get_frame(picam2):
    return picam2.capture_array()  # NumPy array

if __name__ == "__main__":
    picam2 = init_camera()
    time.sleep(0.5)  # let auto-exposure settle
    while True:
        frame = get_frame(picam2)
        cv2.imshow("Frame", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    picam2.stop()

