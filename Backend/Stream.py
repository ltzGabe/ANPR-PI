import os
import numpy as np
import cv2 as cv
from ultralytics import YOLO
from sort.sort import *
import threading
import os
import Utils
import ANPR, plateLookup

mot_tracker = Sort()
previous_ids = set()
compare = False
coco_Model = YOLO("Backend/car_detector.pt")
license_plate_model = YOLO("Backend/license_plate_detector.pt")
lost_countdown = {}
LOST_THRESHOLD = 5
def get_car(license_plate, vehicle_track_ids):
    x1, y1, x2, y2, score, class_id = license_plate

    for xcar1, ycar1, xcar2, ycar2, carID in vehicle_track_ids:
        if x1 > xcar1 and y1 > ycar1 and x2 < xcar2 and y2 < ycar2:
            return xcar1, ycar1, xcar2, ycar2, carID

    return -1, -1, -1, -1, -1

def detectVehicles(frame):
    global previous_ids, lost_countdown
    results = coco_Model(frame,  verbose=False)[0]
    vehicle_classes = {2, 3, 5, 7}  # Class IDs for car, motorcycle, bus, truck
    detections = []
    for detection in results.boxes.data.tolist():
        x1, y1, x2, y2, score, class_id = detection
        class_id = int(class_id)
        if class_id in vehicle_classes:  # Class IDs for car, motorcycle, bus, truck
            detections.append([x1, y1, x2, y2, score])
    if len(detections) == 0:
        tracked_vehicles = mot_tracker.update(np.empty((0, 5)))
    else:
        tracked_vehicles = mot_tracker.update(np.array(detections))
    current_ids = set(int(v[4]) for v in tracked_vehicles)
    newly_lost = previous_ids - current_ids
    for carID in newly_lost:
        if carID not in lost_countdown:
            lost_countdown[carID] = 1

    for carID in list(lost_countdown.keys()):
        if carID in current_ids:
            del lost_countdown[carID]
        else:
            lost_countdown[carID] += 1
            if lost_countdown[carID] >= LOST_THRESHOLD:
                ANPR.enqueue_car(carID, None)
                del lost_countdown[carID]

    previous_ids = current_ids
    license_plate_results = license_plate_model(frame, verbose=False)[0]

    for i, detection in enumerate(license_plate_results.boxes.data.tolist()):
        x1, y1, x2, y2, score, class_id = detection
        xcar1, ycar1, xcar2, ycar2, carID = get_car(detection, tracked_vehicles)  
        if carID != -1:
            license_plate = frame[int(y1):int(y2), int(x1):int(x2)]
            
            cv.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            cv.rectangle(frame, (int(xcar1), int(ycar1)), (int(xcar2), int(ycar2)), (0, 255, 0), 2)
            cv.putText(frame, f'Car ID: {carID}', (int(xcar1), int(ycar1) - 10), cv.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            if license_plate is None or license_plate.size == 0:
                print("ERROR: license_plate is empty")
            else:
                ANPR.enqueue_car(carID, license_plate)
    cv.waitKey(3)


if __name__ == "__main__":
    fileLocation = '/Users/gav/Downloads/Chilwell (Nottingham) Driving Test Centre (Route 3).mp4'
    cap = cv.VideoCapture(fileLocation)
    cap.set(cv.CAP_PROP_POS_FRAMES,62490)
    #start OCR worker thread
    ocr_thread = threading.Thread(target=ANPR.ocr_worker, daemon=True)
    ocr_thread2 = threading.Thread(target=plateLookup.ocr_worker, daemon=True)
    ocr_thread.start()
    ocr_thread2.start()
    print("Started OCR worker threads")
    plates = [] 
    count = 0
    n = 1  # Display every n-th frame
    #empties all folders inside Plates test, if folders do not exist, create them
    if compare == True:
        if not os.path.exists('Backend/Plates test/License Plate'):
            os.makedirs('Backend/Plates test/License Plate')
    while cap.isOpened():
        ret, frame = cap.read()
        if count % n == 0:
            cv.imshow('frame', frame)
            if not ret:
                print("Can't receive frame (stream end?). Exiting ...")
                break
            if compare == True:
                print("Compare mode")
                Utils.compare_parameters(frame, coco_Model, license_plate_model, mot_tracker)
            else:
                detectVehicles(frame)
        if cv.waitKey(1) == ord('q'):
            break
        count += 1 
    
    cap.release()
    cv.destroyAllWindows()


