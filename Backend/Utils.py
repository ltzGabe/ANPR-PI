from sort.sort import *
import cv2 as cv
import numpy as np
import os   
import Stream

def compare_parameters(frame, coco_Model, license_plate_model, mot_tracker):

    results = coco_Model(frame)[0]
    vehicle_classes = {2, 3, 5, 7}
    detections = []

    for x1, y1, x2, y2, score, class_id in results.boxes.data.tolist():
        if int(class_id) in vehicle_classes:
            detections.append([x1, y1, x2, y2, score])
    detections = np.array(detections)

    if detections.size == 0:
        detections = np.empty((0, 5))

    tracked_vehicles = mot_tracker.update(np.array(detections))

    for x1, y1, x2, y2, track_id in tracked_vehicles:
        continue

    license_plate_results = license_plate_model(frame)[0]

    for detection in license_plate_results.boxes.data.tolist():
        x1, y1, x2, y2, score, class_id = detection
        xcar1, ycar1, xcar2, ycar2, carID = Stream.get_car(detection, tracked_vehicles)

        if carID == -1:
            continue

        license_plate = frame[int(y1):int(y2), int(x1):int(x2)]
        sharpness = np.var(cv.Laplacian(license_plate, cv.CV_64F))
        os.makedirs(f'Backend/Plates test/License Plate/{carID}', exist_ok=True)
        cv.imwrite(f'Backend/Plates test/License Plate/{carID}/{sharpness:.2f}.jpg', license_plate)

        if license_plate is None or license_plate.size == 0:
            continue

        # Variations based on current working parameters
        for fx, fy in [(1.0, 1.0), (1.5, 1.2), (2.0, 1.5)]:
            for interp in [cv.INTER_CUBIC, cv.INTER_LINEAR]:
                for morph_ksize in [2, 3]:
                    for morph_op in [cv.MORPH_CLOSE, cv.MORPH_OPEN]:
                        for blur_ksize in [3, 5]:

                            # Resize
                            resized = cv.resize(license_plate, None, fx=fx, fy=fy, interpolation=interp)

                            # Grayscale
                            gray = cv.cvtColor(resized, cv.COLOR_BGR2GRAY)

                            # Otsu threshold
                            _, thresh = cv.threshold(gray, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)

                            # Morphological operation
                            kernel = cv.getStructuringElement(cv.MORPH_RECT, (morph_ksize, morph_ksize))
                            morph = cv.morphologyEx(thresh, morph_op, kernel)

                            # Gaussian blur
                            result = cv.GaussianBlur(morph, (blur_ksize, blur_ksize), 0)

                            sharpness = np.var(cv.Laplacian(result, cv.CV_64F))
                            os.makedirs(f'Backend/Plates test/Comparisons/{carID}', exist_ok=True)

                            interp_name = "cubic" if interp == cv.INTER_CUBIC else "linear"
                            morph_name = "close" if morph_op == cv.MORPH_CLOSE else "open"
                            filename = (f'fx{fx}_fy{fy}_{interp_name}_'
                                        f'morph{morph_name}{morph_ksize}_'
                                        f'blur{blur_ksize}_sharp{sharpness:.2f}.jpg')
                            cv.imwrite(f'Backend/Plates test/Comparisons/{carID}/{filename}', result)
def calculate_sharpness(image):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    laplacian = cv.Laplacian(gray, cv.CV_64F)
    sharpness = laplacian.var()
    return sharpness

def preprocess_image(image):
    if image is None or image.size == 0:
        return None
    image = cv.resize(image, None, fx=2, fy=2, interpolation=cv.INTER_CUBIC)

    image = cv.bilateralFilter(image, 9, 75, 75)

    lab = cv.cvtColor(image, cv.COLOR_BGR2LAB)
    return image  

    l, a, b = cv.split(lab)
    clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    l = clahe.apply(l)
    image = cv.merge((l, a, b))
    image = cv.cvtColor(image, cv.COLOR_LAB2BGR)

    image = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    image = cv.bilateralFilter(image, d=1, sigmaColor=75, sigmaSpace=75)
    image = cv.threshold(image, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)[1]
    return image
    clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
    gray_plate = clahe.apply(gray_plate)
    gray_plate = cv.bilateralFilter(gray_plate, 9, 75, 75)
    denoise = cv.GaussianBlur(gray_plate, (5, 5), 0)
    final_image = cv.adaptiveThreshold(
        denoise,
        255,
        cv.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv.THRESH_BINARY,
        11,   # block size
        10    # C value
    )
    return final_image
    img = cv.resize(image, None, fx=1.5, fy=1.2, interpolation=cv.INTER_CUBIC)
    img = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    clache = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    img = clache.apply(img)
    img = cv.threshold(img, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)[1]
    kernel = cv.getStructuringElement(cv.MORPH_RECT, (3,3))
    img = cv.morphologyEx(img, cv.MORPH_CLOSE, kernel)
    smooth = cv.GaussianBlur(img, (1, 1), 0)
    