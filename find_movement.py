import cv2
import numpy as np

bg = cv2.createBackgroundSubtractorMOG2(
    history=700,
    varThreshold=40,
    detectShadows=False
)

def find_motion(frame):
    fgmask = bg.apply(frame)
    kernel = np.ones((5,5), np.uint8)

    fgmask = cv2.morphologyEx(fgmask, cv2.MORPH_CLOSE, kernel)
    fgmask = cv2.morphologyEx(fgmask, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(
        fgmask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    x_y_w_h = None
    if contours:
        largest = max(contours, key=cv2.contourArea)

        if cv2.contourArea(largest) > 1000:  # tune this
            x, y, w, h = cv2.boundingRect(largest)
            x_y_w_h = (x, y, w, h)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)
    return frame, x_y_w_h