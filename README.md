# ANPR-PI

Number plate recognition in Python. YOLO finds the cars and plates, SORT tracks each car between frames, EasyOCR reads the plate, then it gets looked up on the DVLA API and saved to Postgres through a FastAPI backend. It's meant to run off a Raspberry Pi camera eventually, but right now Stream.py reads a recorded video.

OCR runs on a separate thread from detection. Plate crops are saved per car, and once a car's been gone for 5 frames all its crops get OCR'd and the most common valid reading wins (it has to match a UK plate format and be above 0.3 confidence). Doing it this way stops OCR slowing down the detection loop and means one blurry frame doesn't decide the plate. The DVLA lookup is on a third thread.

Utils.compare_parameters and OCRTest.py are what I used to test different preprocessing (resize, threshold, morphology, blur) against plates I knew the answer to. Examples are in Plates test/TESTS.

Setup:
```
pip install -r Backend/requirements.txt
git clone https://github.com/abewley/sort Backend/sort
```
Copy .env.example to .env and add a Postgres URL and a DVLA API key. Run the API with `uvicorn main:app --reload` from inside Backend/. Then change the video path in Stream.py, make a `Backend/Plates test/Final_correct_plates/` folder and run `python Backend/Stream.py` from the root.

Known issues: some of the /plates routes clash with /plates/{plate}, the repeat/mostRecent endpoints use a plate_id column that doesn't exist yet, and paths are hardcoded.
