import cv2
import sys

if len(sys.argv) < 2:
    print("Usage: python3 play_video.py <video_file>")
    sys.exit(1)

video_path = sys.argv[1]

cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print(f"Error: Could not open video {video_path}")
    sys.exit(1)

fps = cap.get(cv2.CAP_PROP_FPS)
delay = int(1000 / fps) if fps > 0 else 33

print("Playing video — press 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break  # end of video

    cv2.imshow("Video Player", frame)

    if cv2.waitKey(delay) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
