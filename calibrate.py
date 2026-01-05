import time
from adafruit_crickit import crickit
from camera import *
from laser_tracker import LaserTracker

INCREMENTS = 1
INCREMENTS_FINE = 0.2

EXTRA_ITERS = 15

HOME_X = 80
HOME_Y = 90

sleep_time = 0.2
X_LIMITS = 0
TRACK_LASER = 1
FORWARD = 0
REVERSE = 1



def toggle_laser():
    current_state = crickit.drive_1.fraction
    crickit.drive_1.fraction = 0 if current_state == 1.0 else 1.0

def move_servo(servo, angle):
    if 0 <= angle <= 180:
        if servo == 0:
            crickit.servo_1.angle = angle
        elif servo == 1:
            crickit.servo_2.angle = angle
    else:
        print("Angle must be between 0 and 180.")

def get_servo_angle(servo):
    if servo == 0:
        return crickit.servo_1.angle
    elif servo == 1:
        return crickit.servo_2.angle
    else:
        return None


def find_limits(picam2, lasertracker):
    frame = get_frame(picam2)
    start_x = get_servo_angle(0)
    start_y = get_servo_angle(1)
    prev = lasertracker.update(frame)
    ## X LIMITS
    print('Beginning upper limit X search...')
    if prev is None:
        while prev is None:
            frame = get_frame(picam2)
            prev = lasertracker.update(frame)
    while lasertracker.update(frame) is not None:
        laser_pos = lasertracker.update(frame)
        prev = laser_pos
        move_servo(0, get_servo_angle(0) + INCREMENTS)
        cv2.imshow("Frame", frame)
        cv2.waitKey(1)
        time.sleep(0.1)

        frame = get_frame(picam2)
        if lasertracker.update(frame) is None:
            for _ in range(EXTRA_ITERS):
                move_servo(0, get_servo_angle(0) + INCREMENTS * INCREMENTS_FINE)
                time.sleep(sleep_time)
                frame = get_frame(picam2)
                cv2.imshow("Frame", frame)
                cv2.waitKey(1)
                lasertracker.update(frame)

    upper_limit_x = get_servo_angle(0)
    print("Higher X limit found at angle:", upper_limit_x)

    move_servo(0, HOME_X)
    time.sleep(1)
    print('Beginning lower limit X search...')
    prev = lasertracker.update(frame)
    if prev is None:
        while prev is None:
            frame = get_frame(picam2)
            prev = lasertracker.update(frame)

    while lasertracker.update(frame) is not None:
        laser_pos = lasertracker.update(frame)
        prev = laser_pos
        move_servo(0, get_servo_angle(0) - INCREMENTS)
        cv2.imshow("Frame", frame)
        cv2.waitKey(1)
        time.sleep(0.1)
        frame = get_frame(picam2)
        if lasertracker.update(frame) is None:
            for _ in range(EXTRA_ITERS):
                move_servo(0, get_servo_angle(0) - INCREMENTS * INCREMENTS_FINE)
                time.sleep(sleep_time)
                frame = get_frame(picam2)
                cv2.imshow("Frame", frame)
                cv2.waitKey(1)
                lasertracker.update(frame)

    lower_limit_x = get_servo_angle(0)
    print("Lower X limit found at angle:", lower_limit_x)

    move_servo(0, HOME_X)
    time.sleep(1)
    print('Beginning upper limit Y search...')
    prev = lasertracker.update(frame)
    if prev is None:
        while prev is None:
            frame = get_frame(picam2)
            prev = lasertracker.update(frame)
    while lasertracker.update(frame) is not None:
        laser_pos = lasertracker.update(frame)
        prev = laser_pos
        move_servo(1, get_servo_angle(1) + INCREMENTS)
        cv2.imshow("Frame", frame)
        cv2.waitKey(1)
        time.sleep(0.1)

        frame = get_frame(picam2)
        if lasertracker.update(frame) is None:
            for _ in range(EXTRA_ITERS):
                move_servo(1, get_servo_angle(1) + INCREMENTS * INCREMENTS_FINE)
                time.sleep(sleep_time)
                frame = get_frame(picam2)
                lasertracker.update(frame)
                cv2.imshow("Frame", frame)
                cv2.waitKey(1)
    upper_limit_y = get_servo_angle(1)
    print("Higher Y limit found at angle:", upper_limit_y)

    move_servo(1, HOME_Y)
    time.sleep(1)
    print('Beginning lower limit Y search...')
    prev = lasertracker.update(frame)
    if prev is None:
        while prev is None:
            frame = get_frame(picam2)
            prev = lasertracker.update(frame)
    while lasertracker.update(frame) is not None:
        laser_pos = lasertracker.update(frame)
        prev = laser_pos
        move_servo(1, get_servo_angle(1) - INCREMENTS)
        cv2.imshow("Frame", frame)
        cv2.waitKey(1)
        time.sleep(0.1)

        frame = get_frame(picam2)
        if lasertracker.update(frame) is None:
            for _ in range(EXTRA_ITERS):
                move_servo(1, get_servo_angle(1) - INCREMENTS * INCREMENTS_FINE)
                time.sleep(sleep_time)
                frame = get_frame(picam2)
                lasertracker.update(frame)
                cv2.imshow("Frame", frame)
                cv2.waitKey(1)

    lower_limit_y = get_servo_angle(1)
    print("Lower Y limit found at angle:", lower_limit_y)
    move_servo(1, HOME_Y)
    time.sleep(1)
    return lower_limit_x, upper_limit_x, lower_limit_y, upper_limit_y

if __name__ == "__main__":
    picam2 = init_camera()
    laserTracker = LaserTracker()
    time.sleep(0.5)  # let auto-exposure settle

    move_servo(0, HOME_X)
    move_servo(1, HOME_Y)
    time.sleep(1)

    toggle_laser()  # Turn on laser

    lx, hx, ly, hy = find_limits(picam2, laserTracker)
    limits = np.array([lx, hx, ly, hy])
    print("Calibration complete. Limits:", limits)
    np.save("calibration_limits.npy", limits)
    # while True:
    #     frame = get_frame(picam2)
    #     if laserTracker.update(frame) is not None:
    #         laser_pos = laserTracker.update(frame)
    #         cv2.circle(frame, laser_pos, 10, (0, 255, 0), -1)
    #         # print(laser_pos)
    #         cv2.circle(frame, (1470, 641), 10, (0, 0, 255), -1)
    #     cv2.imshow("Laser Detection", frame)

    #     if cv2.waitKey(1) & 0xFF == ord('q'):
    #         break

    toggle_laser()  # Turn off laser
    picam2.stop()

    