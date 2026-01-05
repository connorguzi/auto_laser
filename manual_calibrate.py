import time
from adafruit_crickit import crickit
from camera import *
from laser_tracker import LaserTracker
from servo import *

HOME_X = 80
HOME_Y = 90


# --- Initial angles ---
servo0_angle = HOME_X
servo1_angle = HOME_Y
move_servo(0, servo0_angle)
move_servo(1, servo1_angle)
STEP = 2  # degrees per keypress (tune this)

# --- Picamera2 setup ---
picam2 = init_camera()

time.sleep(0.3)

print("Controls:")
print("  Servo 0: LEFT / RIGHT arrows")
print("  Servo 1: UP / DOWN arrows")
print("  ESC to quit")

# --- Main loop ---
laser_on()
limits = []
while True:
    frame = get_frame(picam2)

    # Display current angles on image
    cv2.putText(frame, f"Servo 0: {servo0_angle:3d}", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
    cv2.putText(frame, f"Servo 1: {servo1_angle:3d}", (10, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    cv2.imshow("PiCam Servo Control", frame)

    key = cv2.waitKey(1) & 0xFF
    # ESC quits
    if key == 27:
        break

    # Arrow keys (OpenCV codes)
    if key == ord('a'):       # LEFT
        servo0_angle = max(0, servo0_angle - STEP)
        move_servo(0, servo0_angle)

    elif key == ord('d'):     # RIGHT
        servo0_angle = min(180, servo0_angle + STEP)
        move_servo(0, servo0_angle)

    elif key == ord('w'):     # UP
        servo1_angle = min(180, servo1_angle + STEP)
        move_servo(1, servo1_angle)

    elif key == ord('s'):     # DOWN
        servo1_angle = max(0, servo1_angle - STEP)
        move_servo(1, servo1_angle)

    elif key == ord('q'):     # HOME
        limits.append([servo0_angle, servo1_angle])
        if len(limits) == 4:
            break

# --- Cleanup ---
cv2.destroyAllWindows()
picam2.stop()
laser_off()
for i, limit in enumerate(limits):
    if i == 0 or i == 1:
        limits[i] = limit[0]
    else:
        limits[i] = limit[1]

print("Calibration limits:", limits)
np.save("calibration_limits.npy", np.array(limits))
