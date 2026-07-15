import os
import queue
import requests
from dotenv import load_dotenv
load_dotenv()
plate_queue = queue.Queue() 
api_key = os.getenv("API_KEY")
import re
from datetime import datetime

def send_to_api(plate, make, colour, fuel_type, 
                engine_capacity, co2_emissions, 
                tax_status, tax_due_date, mot_status,
                  year_of_manufacture, month_of_first_registration, 
                  euro_status, marked_for_export, 
                   type_approval, revenue_weight, 
                  real_driving_emissions, automated_vehicle, wheelplan, date_of_last_v5c_issued):
    print(f"Sending to API: Plate: {plate}, Make: {make}, Colour: {colour}, Fuel Type: {fuel_type}, Engine Capacity: {engine_capacity}, CO2 Emissions: {co2_emissions}, Tax Status: {tax_status}, Tax Due Date: {tax_due_date}, MOT Status: {mot_status}, Year of Manufacture: {year_of_manufacture}, Month of First Registration: {month_of_first_registration}, Euro Status: {euro_status}, Marked for Export: {marked_for_export}, Type Approval: {type_approval}, Revenue Weight: {revenue_weight}, Real Driving Emissions: {real_driving_emissions}, Automated Vehicle: {automated_vehicle}, Wheelplan: {wheelplan}")
    data = {
            "plate": plate,
            "make": make,
            "colour": colour,
            "fuel_type": fuel_type,
            "engine_capacity": engine_capacity,
            "co2_emissions": co2_emissions,
            "tax_status": tax_status,
            "tax_due_date": tax_due_date,
            "mot_status": mot_status,
            "year_of_manufacture": year_of_manufacture,
            "month_of_first_registration": month_of_first_registration,
            "euro_status": euro_status,
            "marked_for_export": marked_for_export,
            "date_of_last_v5c_issued": date_of_last_v5c_issued,
            "type_approval": type_approval,
            "revenue_weight": revenue_weight,
            "real_driving_emissions": real_driving_emissions,
            "automated_vehicle": automated_vehicle,
            "wheelplan": wheelplan,
    }
    try:
        response = requests.post(f"http://localhost:8000/detection/plate", json=data)
        if response.status_code == 200:
            print(f"Successfully sent data for Plate: {plate}")
        else:
            print(f"Failed to send data for Plate: {plate}, Status Code: {response.status_code}")
    except Exception as e:
        print(f"Error sending data for Plate: {plate}, Error: {e}")    
    
def clean_plate(plate):
    plate = plate.upper()
    plate = re.sub(r'[^A-Z0-9]', '', plate)
    return plate

def enqueue_plate(plate):
    plate_queue.put(plate)

def parse_dvla_response(api_response):
    return {
        "plate": api_response.get("registrationNumber"),
        "tax_status": api_response.get("taxStatus"),
        "tax_due_date": api_response.get("taxDueDate"),
        "mot_status": api_response.get("motStatus"),
        "make": api_response.get("make"),
        "year_of_manufacture": api_response.get("yearOfManufacture"),
        "engine_capacity": api_response.get("engineCapacity"),
        "co2_emissions": api_response.get("co2Emissions"),
        "fuel_type": api_response.get("fuelType"),
        "marked_for_export": api_response.get("markedForExport"),
        "colour": api_response.get("colour"),
        "type_approval": api_response.get("typeApproval"),
        "revenue_weight": api_response.get("revenueWeight"),
        "euro_status": api_response.get("euroStatus"),
        "date_of_last_v5c_issued": api_response.get("dateOfLastV5CIssued"),
        "real_driving_emissions": api_response.get("realDrivingEmissions"),
        "automated_vehicle": api_response.get("automatedVehicle"),
        "wheelplan": api_response.get("wheelplan"),
        "month_of_first_registration": api_response.get("monthOfFirstRegistration"),
    }

def plate_lookup(plate):
    data = {"registrationNumber": clean_plate(plate)}
    print("looking up plate:", plate)
    try:
        response = requests.post(
            "https://driver-vehicle-licensing.api.gov.uk/vehicle-enquiry/v1/vehicles",
            json=data,
            headers={"x-api-key": api_key},
            timeout=10
        )
        response.raise_for_status()
        parsed_data = parse_dvla_response(response.json())
        send_to_api(**parsed_data)
    except requests.exceptions.RequestException as e:
        print(f"DVLA API request failed for plate {plate}: {e}")

def ocr_worker():
    while True:
        plate = plate_queue.get()  
        if plate is None:
            continue
        print(f"Received plate for OCR: {plate}")
        plate_lookup(plate)