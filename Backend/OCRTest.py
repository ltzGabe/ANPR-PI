import os
import cv2
import easyocr
import re
import pytesseract
from PIL import Image

test = True
if not test:
    reader = easyocr.Reader(['en'], gpu=True) 
else:
    print("Test")
def confidence_score(file, folder):
    img = cv2.imread(file)
    if img is None:
        return 0.0, "Image not found"
    data = reader.readtext(
            img,
            allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        )
    confidences = [row[2] for row in data if len(row) > 2]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

    data_sorted = sorted(data, key=lambda row: row[0][0][0])
    text = " ".join([row[1] for row in data_sorted]) if data_sorted else ""

    if text == "":
        return 0.0, "No text detected"
    accept_plate(text, avg_confidence, os.path.basename(file), folder)
    return avg_confidence, text

def accept_plate(text, avg_conf, image_name, folder_name, threshold=0.50):
    pattern = r'^[A-Z]{2}\d{2}[A-Z]{3}$|^([A-Z]{2}\d{2})\s([A-Z]{3})|^([A-Z]{1}\d{1})\s([A-Z]{3})$|^([A-Z]{1}\d{3})\s([A-Z]{3})$'
    output_base = '/Users/gav/Desktop/PlateRecognition/Backend/Plates test/Confidence Scores'

    if avg_conf < threshold:
        return False

    if re.match(pattern, text):
        folder_path = os.path.join(output_base, folder_name)
        text_dir = os.path.join(folder_path, "texts")
        os.makedirs(text_dir, exist_ok=True)
        with open(os.path.join(text_dir, "accepted plates.txt"), "a") as f:
            f.write(f"{image_name}: Confidence={avg_conf:.3f}, Text='{text}'\n")
        return True
    return False

def remove_incorrect_plates(file, target_file):
    correct_plate = ["RO62USB",
                     "HG07WCX",
                     "LS16XLL",
                     "HV03HPP", 
                     "YX04SKF", 
                     "ETO7MTN", 
                     "AF61VRO",
                     "LL63DVU",
                     "EK17NCY",
                     "J333XKB",
                     "EK17NCY",
                     "LA17MHX",
                     "MJ65OTX",
                     "MC14OMA",
                     "RE03VCL",
                     "DC11GGO",
                     "LC61VLO",
                     "H472RDW",
                     "LRO3EAF",
                     "EN13KLW",
                     "LA54WVC",
                     "HV67XVE",
                     "FJ17XUE",
                        ]
    pattern = r"^fx([\d.]+)_fy([\d.]+)_([a-z]+)_morph([a-z]+)(\d+)_blur(\d+)_sharp([\d.]+)\.jpg: Confidence=([\d.]+), Text='(.*?)'$"

    count = 0
    with open(file, "r") as f, open(target_file, "a") as out:
        for line in f:
            print(line)
            count += 1
            match = re.match(pattern, line.strip())
            if match:
                fx, fy, interp, morph_op, morph_ksize, blur, sharp, confidence, detected_text = match.groups()
                clean_detected_text = detected_text.replace(" ", "")
                if clean_detected_text in correct_plate:
                    out.write(f"{fx},{fy},{interp},{morph_op},{morph_ksize},{blur},{sharp},{confidence},{detected_text}\n")
                    print("KEEP:", detected_text)
        print(count)


if __name__ == "__main__":
    if test == True:
        target_file = '/Users/gav/Desktop/PlateRecognition/Backend/Plates test/accepted plates/correct plates.csv'
        base_path = '/Users/gav/Desktop/PlateRecognition/Backend/Plates test/Confidence Scores'
        with open(target_file, "w") as out:
            out.write("fx,fy,interp,morph_op,morph_ksize,blur,sharp,confidence,detected_text\n")
        for folder in os.listdir(base_path):
            folder_path = os.path.join(base_path, folder, "texts/accepted plates.txt")
            if not os.path.isfile(folder_path):
                continue
            remove_incorrect_plates(folder_path,target_file)
       
    else:
        count = 1
        base_path = '/Users/gav/Desktop/PlateRecognition/Backend/Plates test/Comparisons'
        output_base = '/Users/gav/Desktop/PlateRecognition/Backend/Plates test/Confidence Scores'
        for folder in os.listdir(base_path):
            folder_path = os.path.join(base_path, folder)
            if not os.path.isdir(folder_path):
                continue
            os.makedirs(os.path.join(output_base, folder), exist_ok=True)
            for image in os.listdir(folder_path):
                count = count + 1
                file_path = os.path.join(folder_path, image)
                avg_conf, text = confidence_score(file_path, folder)
                print(f"Processed file number_{count}: Confidence={avg_conf:.2f}, Text='{text}'")
                if not os.path.exists(os.path.join(output_base, folder, "texts/confidence_scores.txt")):
                    os.makedirs(os.path.join(output_base, folder, "texts"), exist_ok=True)
                with open(os.path.join(output_base, folder, "texts/confidence_scores.txt"), "a") as f:
                    f.write(f"{image}: Confidence={avg_conf:.2f}, Text='{text}'\n") 