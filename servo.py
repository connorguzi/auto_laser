import time
from adafruit_crickit import crickit

def toggle_laser():
    current_state = crickit.drive_1.fraction
    crickit.drive_1.fraction = 0 if current_state == 1.0 else 1.0

def laser_on():
    crickit.drive_1.fraction = 1.0

def laser_off():
    crickit.drive_1.fraction = 0.0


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

if __name__ == "__main__":
    print("1 Servo demo!")
    angle = 90
    print("Moving servo #1")
    crickit.servo_1.angle = 90 # right
    crickit.drive_1.frequency = 1000

    ON = 1.0
    OFF = 0.0
    laser = OFF
    crickit.drive_1.fraction = OFF
    while True:
        key = input("Enter angle 0-180 (or 'exit'): ")
        if key.lower() == 'exit':
            break
        try:
            angle = int(key)
            if 0 <= angle <= 180:
                crickit.servo_2.angle = angle
            elif angle < 0 or angle > 180:
                toggle_laser()
            else:
                print("Please enter a valid angle between 0 and 180.")
        except ValueError:
            print("Invalid input. Please enter a number between 0 and 180 or 'exit' to quit.")
        # time.sleep(5)
        # crickit.servo_1.angle = 0 # middle
        # time.sleep(5)
        # crickit.servo_1.angle = 90 # left
        # time.sleep(5)
        # crickit.servo_1.angle = 180 # middle
        # time.sleep(5)