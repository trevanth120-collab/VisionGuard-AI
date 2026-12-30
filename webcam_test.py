
import cv2

# Open the default webcam
camera = cv2.VideoCapture(0)

# Check whether webcam opened successfully
if not camera.isOpened():
    print("Error: Could not access webcam.")
    exit()

print("Webcam started successfully!")
print("Press Q to close the camera.")

while True:

    # Capture a frame
    success, frame = camera.read()

    if not success:
        print("Error: Could not read frame.")
        break

    # Display the webcam frame
    cv2.imshow("VisionGuard AI - Webcam Test", frame)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release camera resources
camera.release()
cv2.destroyAllWindows()

print("Webcam closed successfully!")
