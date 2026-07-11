import cv2
import numpy as np
from ultralytics import YOLO

model = YOLO("./yolo26n.pt")

width, height = 500, 700
pts_src = np.array([[860, 390], [1056, 390], [1870, 925], [0, 925]], dtype=np.float32)
pts_dst = np.array([[0, 0], [width, 0], [width, height], [0, height]], dtype=np.float32)

matrix = cv2.getPerspectiveTransform(pts_src, pts_dst)

cap = cv2.VideoCapture("./Highway.mp4")

fps = 30 if cap.get(cv2.CAP_PROP_FPS) == 0 else cap.get(cv2.CAP_PROP_FPS)

METERS_PER_PIXEL_X = 21.0 / width
METERS_PER_PIXEL_Y = 200.0 / height

track_history = {}
speed_history = {}

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model.track(frame, persist=True)

    for result in results:
        boxes = result.boxes

        if boxes is not None and boxes.id is not None:
            track_ids = boxes.id.int().cpu().tolist()

            for box, track_id in zip(boxes, track_ids):
                xmin, ymin, xmax, ymax = map(int, box.xyxy[0])

                center_x = (xmin + xmax) // 2
                center_bottom = (center_x, ymax)

                point = np.array([[[center_bottom[0], center_bottom[1]]]], dtype=np.float32)
                transformed_point = cv2.perspectiveTransform(point, matrix)
                x_new, y_new = transformed_point[0][0]

                if track_id not in track_history:
                    track_history[track_id] = []
                track_history[track_id].append((x_new, y_new))

                if len(track_history[track_id]) > 30:
                    track_history[track_id].pop(0)

                if len(track_history[track_id]) > 6:
                    prev_x_new, prev_y_new = track_history[track_id][-6]

                    dx = (x_new - prev_x_new) * METERS_PER_PIXEL_X
                    dy = (y_new - prev_y_new) * METERS_PER_PIXEL_Y
                    distance_meters = np.sqrt(dx**2 + dy**2)

                    time_seconds = 6.0 / fps
                    speed_mps = distance_meters / time_seconds
                    speed_kmh = speed_mps * 3.6

                    if track_id not in speed_history:
                        speed_history[track_id] = []
                    
                    if 0 < speed_kmh < 250:
                        speed_history[track_id].append(speed_kmh)

                    if len(speed_history[track_id]) > 15:
                        speed_history[track_id].pop(0)

                    speed_list = speed_history[track_id]
                    avg_speed = sum(speed_list) / len(speed_list) if speed_list else speed_kmh
                    
                    cv2.putText(frame, f"{int(avg_speed)} km/h", (xmin, ymin - 10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                cv2.rectangle(frame, (xmin, ymin), (xmax, ymax), (0, 255, 0), 1)

    cv2.imshow("Highway Speed Estimation", frame)

    if cv2.waitKey(15) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()