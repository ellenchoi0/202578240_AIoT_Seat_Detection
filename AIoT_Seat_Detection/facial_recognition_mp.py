import cv2
import mediapipe as mp
import socket
import json
import time

HOST = '127.0.0.1'
PORT = 3105

upload_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
upload_client.connect((HOST, PORT))

def send_cin(con, msg):
    cin = {'ctname': con, 'con': msg}
    msg = json.dumps(cin) + '<EOF>'
    upload_client.sendall(msg.encode('utf-8'))
    print(f"send {msg} to {con}")

options = mp.tasks.vision.FaceDetectorOptions(
    base_options=mp.tasks.BaseOptions(
        model_asset_path="blaze_face_short_range.tflite"
    ),
    running_mode=mp.tasks.vision.RunningMode.IMAGE,
    min_detection_confidence=0.5
)

cap = cv2.VideoCapture(0)

with mp.tasks.vision.FaceDetector.create_from_options(options) as detector:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )
        result = detector.detect(mp_image)

        if result.detections:
            face = "1"
            for detection in result.detections:
                box = detection.bounding_box
                x = box.origin_x
                y = box.origin_y
                w = box.width
                h = box.height
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            label = "Face Detected"
            color = (0, 255, 0)
        else:
            face = "0"
            label = "No Face"
            color = (0, 0, 255)

        cv2.putText(frame, label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        send_cin("facial_recognition", face)
        cv2.imshow("MediaPipe Face Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(0.4)

cap.release()
cv2.destroyAllWindows()
upload_client.close()
