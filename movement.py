from picamera2 import Picamera2
import numpy as np
import time
import cv2


threshold = 25
MIN_AREA = 500

picam2 = Picamera2()

config = picam2.create_preview_configuration(
    main={"size": (640, 480), "format": "RGB888"}
)
picam2.configure(config)

picam2.start()

time.sleep(0.5)  # let auto-exposure settle
prev_frame = picam2.capture_array()  # NumPy array

while True:
    frame = picam2.capture_array()  # NumPy array
    diff = np.abs(frame.astype(np.int16) - prev_frame.astype(np.int16))
    diff_gray = np.mean(diff, axis=2)

    mask = (diff_gray > threshold).astype(np.uint8)
    mask = cv2.medianBlur(mask * 255, 5)
    kernel = np.ones((3,3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    # num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask)
    # for i in range(1, num_labels):  # skip background
    #     area = stats[i, cv2.CC_STAT_AREA]
    #     if area < MIN_AREA:
    #         continue
    #     x = stats[i, cv2.CC_STAT_LEFT]
    #     y = stats[i, cv2.CC_STAT_TOP]
    #     w = stats[i, cv2.CC_STAT_WIDTH]
    #     h = stats[i, cv2.CC_STAT_HEIGHT]

    #     cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    cv2.imshow("Mask", mask)
    
    prev_frame = frame
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

picam2.stop()
