import cv2

cap = cv2.VideoCapture('/dev/video5')

if not cap.isOpened():
    print(f"Camera not opened")