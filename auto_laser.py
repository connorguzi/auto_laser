import time
from adafruit_crickit import crickit
from camera import *
from servo import *
from find_movement import *

class PID_Controller:
    def __init__(self, Kp, Ki, Kd, setpoint=(0, 0)):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.setpoint = setpoint
        self.last_error = 0
        self.integral = 0

    def update(self, measurement):
        error = self.setpoint - measurement
        self.integral += error
        derivative = error - self.last_error
        output = (self.Kp * error) + (self.Ki * self.integral) + (self.Kd * derivative)
        self.last_error = error
        return output




def pix2ang(u, v, limits):
    x_angle = limits[0] + (limits[1] - limits[0]) * (u / 1640)
    y_angle = limits[2] + (limits[3] - limits[2]) * (v / 1232)
    return x_angle, y_angle

def get_opposite(u, v, center_x=1640//2, center_y=1232//2):
    du = u - center_x
    dv = v - center_y
    opp_u = int(center_x - du)
    opp_v = int(center_y - dv)
    return opp_u, opp_v


if __name__ == "__main__":
    limits = np.load("calibration_limits.npy")
    HOME_X = (limits[0] + limits[1]) // 2
    HOME_Y = (limits[2] + limits[3]) // 2
    x_angle = limits[1]
    move_servo(0, HOME_X)
    move_servo(1, 0)
    laser_on()
    picam2 = init_camera()
    time.sleep(0.5)  # let auto-exposure settle

    frame = get_frame(picam2)

    # Switch Setup
    ss = crickit.seesaw
    BUTTON_1 = crickit.SIGNAL1
    ss.pin_mode(BUTTON_1, ss.INPUT_PULLUP)

    while True:
        if not ss.digital_read(BUTTON_1):
            laser_on()
            frame, box = find_motion(frame)
            if box is not None:
                x, y, w, h = box
                u = x + w // 2
                v = y + h // 2
                opp_u, opp_v = get_opposite(u, v)
                yaw, pitch = pix2ang(opp_u, opp_v, limits)
                move_servo(0, int(yaw))
                move_servo(1, int(pitch))
            # cv2.imshow("Frame", frame)
            frame = get_frame(picam2)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            move_servo(0, HOME_X)
            move_servo(1, HOME_Y)
            laser_off()
    picam2.stop()
    cv2.destroyAllWindows()
    laser_off()
