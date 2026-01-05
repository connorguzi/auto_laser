from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import FfmpegOutput
import cv2
import time

OUTPUT_FILE = "video.mp4"

picam2 = Picamera2()

# Video configuration
video_config = picam2.create_video_configuration(
    main={"size": (1280, 720), "format": "RGB888"},
    controls={"FrameRate": 30}
)

picam2.configure(video_config)

# Encoder + MP4 output
encoder = H264Encoder(bitrate=10_000_000)
output = FfmpegOutput(OUTPUT_FILE)

picam2.start_preview()   # Uses Qt/OpenCV-safe preview
picam2.start()

picam2.start_recording(encoder, output)

print("Recording... press 'q' in the preview window to stop")

while True:
    frame = picam2.capture_array()
    cv2.imshow("Camera Preview", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

picam2.stop_recording()
picam2.stop()
cv2.destroyAllWindows()

print(f"Saved to {OUTPUT_FILE}")

