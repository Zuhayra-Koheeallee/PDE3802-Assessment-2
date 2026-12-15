import cv2

camera =cv2.VideoCapture(0,cv2.CAP_V4L2)

while True:
    success, frame= camera.read()
    if not success:
        break

    cv2.imshow("Live Camera", frame)

    if cv2.waitKey(1) == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
