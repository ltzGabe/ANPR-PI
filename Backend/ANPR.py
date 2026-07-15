import os
import queue
import threading
import cv2 as cv
import time
import re
from matplotlib import image
import requests
import Utils
from collections import Counter
import plateLookup
from datetime import datetime
USE_PADDLE = False  
if USE_PADDLE:
    from paddleocr import PaddleOCR
    paddle_reader = PaddleOCR(use_angle_cls=True, lang='en', device='gpu', )
else:
    import easyocr
    reader = easyocr.Reader(['en'], gpu=True)
created_dirs = set()  # outside ocr_worker
car_queue = queue.Queue()
plate_queue = queue.Queue() 
debug = False
pattern = r'^[A-Z]{2}\d{2}[A-Z]{3}$|^([A-Z]{1}\d{1})([A-Z]{3})$|^([A-Z]{1}\d{3})([A-Z]{3})$'

def enqueue_car(carID, image    ):
    car_queue.put((carID, image))

def accept_plate(text, avg_conf, threshold=0.30):
    if avg_conf < threshold:
        return False
    if re.match(pattern, text):
        return True
    return False
def send_to_api(carID,text, confidence ):
    print(f"Sending to API: Car ID: {carID}, Plate: {text}, Confidence: {confidence:.2f}")
    data = {
        "plate": text,
        "timestamp": datetime.now().isoformat(),
        "lat": None,
        "lng": None
    }
    try:
        response = requests.post(f"http://localhost:8000/detection/detections", json=data)
        if response.status_code == 200:
            print(f"Successfully sent data for Car ID: {carID}")
        else:
            print(f"Failed to send data for Car ID: {carID}, Status Code: {response.status_code}")
    except Exception as e:
        print(f"Error sending data for Car ID: {carID}, Error: {e}")    
    
def detect_plates(image):
    if USE_PADDLE: 
        if image is None:
            return 0.0, "Preprocessing failed"
        result = paddle_reader.ocr(image)
        if not result or not result[0]:
            return 0.0, "No text detected"
        res = result[0]
        texts = res.get('rec_texts', [])
        scores = res.get('rec_scores', [])
        if not texts:
            return 0.0, "No text detected"
        avg_confidence = sum(scores) / len(scores) if scores else 0.0
        polys = res.get('rec_polys', [])
        if polys:
            paired = sorted(zip(polys, texts), key=lambda x: x[0][0][0])
            texts = [t for _, t in paired]
        text = re.sub(r'[^A-Z0-9]', '', "".join(texts).upper())
        if text == "":
            return 0.0, "No text detected"
        return avg_confidence, text
    else:
        if image is None:
            return 0.0, "Preprocessing failed"
        data = reader.readtext(
                image,
                allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
            )
        confidences = [row[2] for row in data if len(row) > 2]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

        data_sorted = sorted(data, key=lambda row: row[0][0][0])
        text = " ".join([row[1] for row in data_sorted]) if data_sorted else ""
        text  = text.replace(" ", "")
        if text == "":
            return 0.0, "No text detected"
        return avg_confidence, text
def ocr_worker():
    car_results = {}  # {carID: [plate_imgs]}
    
    while True:
        carID, plate_img = car_queue.get()

        try:
            if plate_img is None:
                if carID not in car_results or len(car_results[carID]) == 0:
                    continue
                frames = car_results.pop(carID)
                best_text, best_conf, number_of_occurrences = get_best_plate(frames,carID)
                plateLookup.enqueue_plate(best_text)
                if best_text:
                    if accept_plate(best_text, best_conf):
                        send_to_api(carID, best_text, best_conf)
                        with open("Backend/Plates test/Final_correct_plates/plates.csv", "a") as f:
                            f.write(f"Car: {carID},{best_conf:.2f},{best_text},{number_of_occurrences}\n")

            else:
                preprocessed = Utils.preprocess_image(plate_img)
                if debug:
                    sharpness = Utils.calculate_sharpness(plate_img)
                    if carID not in created_dirs:
                        os.makedirs(f'Backend/Plates test/License Plate/{carID}', exist_ok=True)
                        os.makedirs(f'Backend/Plates test/processed_license_plate/{carID}', exist_ok=True)
                        created_dirs.add(carID)

                    cv.imwrite(f'Backend/Plates test/License Plate/{carID}/{sharpness:.2f}.jpg', plate_img)
                    cv.imwrite(f'Backend/Plates test/processed_license_plate/{carID}/{sharpness:.2f}.jpg',preprocessed )
                if carID not in car_results:
                    car_results[carID] = []
                car_results[carID].append(preprocessed)

        finally:
            car_queue.task_done()

def get_best_plate(frames,carID):
    patterns = [
        (r'^[A-Z]{2}\d{2}[A-Z]{3}$', 3),       # AB12CDE — current format, highest priority
        (r'^[A-Z]{1}\d{3}[A-Z]{3}$', 2),      # A123 BCD — older format
        (r'^[A-Z]{1}\d{1}[A-Z]{3}$', 1),      # A1 BCD — oldest format, lowest priority
    ]

    def score_plate(text):
        for pattern, score in patterns:
            if re.match(pattern, text):
                return score
        return 0  

    results = []
    with open("Backend/Plates test/Final_correct_plates/all_plates.csv", "a") as f:
        for plate_img in frames:
            confidence, text = detect_plates(plate_img)
            f.write(f"{carID},{confidence:.2f},{text}\n")
            if accept_plate(text, confidence):
                priority = score_plate(text)
                results.append((text, confidence, priority))

    if not results:
        return None, 0.0, 0

    results.sort(key=lambda x: (x[2], x[1]), reverse=True)
    top_priority = results[0][2]
    top_results = [(text, conf) for text, conf, priority in results if priority == top_priority]
    text_counts = Counter(text for text, _ in top_results)
    best_text = text_counts.most_common(1)[0][0]
    if best_text == "":
        return None, 0.0, 0
    number_of_occurrences = text_counts.most_common(1)[0][1]
    winning_confs = [conf for text, conf in top_results if text == best_text]
    avg_conf = sum(winning_confs) / len(winning_confs)

    return best_text, avg_conf, number_of_occurrences
