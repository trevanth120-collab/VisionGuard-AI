
import cv2

# Access DroidCam virtual webcam
camera = cv2.VideoCapture(1)

if not camera.isOpened():
    print("Cannot access DroidCam camera")
    exit()

print("Android camera connected to VisionGuard AI!")
print("Press Q to exit")

while True:
    success, frame = camera.read()

    if not success:
        print("Cannot read camera frame")
        break

    cv2.imshow("VisionGuard AI - Android Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("Mobile camera stopped!")
