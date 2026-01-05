import time
from adafruit_crickit import crickit
from camera import *
from servo import *


test_point = 1040, 850

def pix2ang(u, v, limits):
    x_angle = limits[0] + (limits[1] - limits[0]) * (u / 1640)
    y_angle = limits[2] + (limits[3] - limits[2]) * (v / 1232)
    return x_angle, y_angle






limits = np.load("calibration_limits.npy")
HOME_X = (limits[0] + limits[1]) // 2
HOME_Y = (limits[2] + limits[3]) // 2
x_angle = limits[1]
move_servo(0, x_angle)
time.sleep(1)
if __name__ == "__main__":
    # toggle_laser()
    laser_on()
    picam2 = init_camera()
    time.sleep(0.5)  # let auto-exposure settle
    yaw, pitch = pix2ang(test_point[0], test_point[1], limits)
    move_servo(0, yaw)
    move_servo(1, pitch)
    time.sleep(1)
    frame = get_frame(picam2)
    cv2.circle(frame, (test_point[0], test_point[1]), 10, (0, 255, 0), 2)
    while True:
        
        cv2.imshow("Frame", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    draw_square(limits)
    laser_off()
    picam2.stop()
