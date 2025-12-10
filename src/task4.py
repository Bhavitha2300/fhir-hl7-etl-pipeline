# Used to send HTTP requests to OpenEMR and the target FHIR server
import requests

# Used to read and write JSON data (templates, responses, tokens)
import json

# Used to generate current timestamps (performedDateTime)
import datetime

# Used to build paths like data/procedure_task4.json safely
from pathlib import Path

# Used to pretty-print JSON responses for debugging
from pprint import pprint


# Base URL for the OpenEMR FHIR server (source system)
OPENEMR_URL = "https://in-info-web20.luddy.indianapolis.iu.edu/apis/default/fhir"

# Base URL for the target FHIR server (destination system)
TARGET_URL = "http://159.203.105.138:8080/fhir"


# Standard FHIR JSON headers for communication with the target server
HEADERS_FHIR = {"Accept": "application/fhir+json", "Content-Type": "application/fhir+json"}

# Path to the local file that stores the access token for OpenEMR
TOKEN_FILE = Path(__file__).parent / "data" / "access_token.json"

# Directory where local JSON template and output IDs are stored
DATA_DIR = Path(__file__).parent / "data"


# Read the OpenEMR access token from a local JSON file
def get_access_token_from_file():
    if not TOKEN_FILE.exists():
        print("Error: access_token.json file not found.")
        return None
    try:
        with open(TOKEN_FILE, 'r') as json_file:
            return json.load(json_file).get("access_token")
    except Exception as e:
        print(f"Error reading token: {e}")
        return None


# Build HTTP headers that include the Bearer token for OpenEMR API calls
def get_headers():
    access_token = get_access_token_from_file()
    if not access_token:
        return None
    return {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/fhir+json",
        "Content-Type": "application/fhir+json"
    }

def get_target_patient_id():
    """
    Load the cloned patient from Task 1 (patient.json) and return its resource ID.
    """
    patient_file = DATA_DIR / "patient.json"

    if not patient_file.exists():
        print(f"Error: {patient_file} not found. Run Task 1 first.")
        return None

    try:
        with open(patient_file, "r") as f:
            patient_resource = json.load(f)
        patient_id = patient_resource.get("id")
        if not patient_id:
            print("Error: No 'id' field found in patient.json")
            return None
        return patient_id
    except Exception as e:
        print(f"Error reading patient.json: {e}")
        return None

# Extract step: check if a Procedure already exists for this patient in OpenEMR
def check_openemr_procedure(patient_id):
    url = f'{OPENEMR_URL}/Procedure?patient={patient_id}'
    print(f"\nSearch Query: GET {url}")

    try:
        # Call OpenEMR to list Procedure resources for the given patient
        response = requests.get(url, headers=get_headers())
        if response.status_code == 200:
            bundle = response.json()
            total = bundle.get('total', 0)
            print(f"Found {total} existing procedures on OpenEMR.")
            # If at least one exists, reuse the first one as our starting point
            if total > 0:
                return bundle['entry'][0]['resource']
        # If no procedures found or total is 0, return None to fall back to template
        return None
    except Exception as e:
        print(f"Error checking OpenEMR: {e}")
        return None


# Transform step: load Procedure template from disk and link it to the target patient
def prepare_procedure_payload(target_patient_id):
    try:
        # Point to the local JSON template for the procedure resource
        file_path = DATA_DIR / "procedure_task4.json"
        if not file_path.exists():
            print(f"Error: {file_path} not found.")
            return None

        # Open and parse the template JSON into a Python dictionary
        with open(file_path, 'r') as f:
            procedure = json.load(f)

        # Update the subject reference to point to the cloned patient on the target server
        procedure['subject']['reference'] = f"Patient/{target_patient_id}"

        # Set performedDateTime to the current timestamp
        procedure['performedDateTime'] = datetime.datetime.now().isoformat()

        return procedure

    except Exception as e:
        print(f"Error preparing procedure JSON: {e}")
        return None


# Load step: post the Procedure resource to the target FHIR server
def post_procedure_to_target(procedure_json):
    url = f"{TARGET_URL}/Procedure"

    # Remove any existing id so the target server can assign its own
    if "id" in procedure_json:
        del procedure_json["id"]
    # Remove meta from the original server so it doesn't conflict on the target
    if "meta" in procedure_json:
        del procedure_json["meta"]

    try:
        # Send the Procedure to the target server
        response = requests.post(url, headers=HEADERS_FHIR, json=procedure_json)
        # Raise an exception if the HTTP status code indicates an error
        response.raise_for_status()

        print("Procedure posted successfully.")
        # Pretty-print the full created Procedure resource for review
        new_proc = response.json()
        pprint(new_proc)

        # Capture the new Procedure ID from the target server response
        proc_id = new_proc.get("id")
        if proc_id:
            # Save the new Procedure ID to a text file for later verification
            with open(DATA_DIR / "procedure_id.txt", "w") as f:
                f.write(proc_id)
            print("Procedure ID saved to procedure_id.txt")

        return proc_id

    except requests.exceptions.RequestException as e:
        print(f"Error creating procedure: {e}")
        if 'response' in locals():
            print(response.text)
        return None


# Verify step: read back the created Procedure from the target server to confirm it exists
def get_EHR_procedure():
    try:
        # Read the Procedure ID that was saved after creation
        with open(DATA_DIR / "procedure_id.txt", "r") as f:
            proc_id = f.read().strip()

        # Build the URL to retrieve the specific Procedure resource
        url = f'{TARGET_URL}/Procedure/{proc_id}'
        response = requests.get(url, headers=HEADERS_FHIR)
        print(f"\nVerify GET {response.url}")

        # Check that the target server returns HTTP 200 for that Procedure ID
        if response.status_code == 200:
            print("Verification Successful")
        else:
            print(f"Verification Failed: {response.status_code}")

    except FileNotFoundError:
        print("procedure_id.txt not found.")


# Main ETL driver: extract from OpenEMR or template, transform fields, load to target, then verify
if __name__ == '__main__':
    # Ensure we have a valid token before making any API calls
    token = get_access_token_from_file()
    if not token:
        exit()

    print("\nTASK 4: PROCEDURE ETL\n")

    # Patient on OpenEMR (source system)
    SOURCE_PATIENT_ID = "9d035959-3279-4692-a257-28ad99eb7a0d"

    # Cloned patient ID on the target FHIR server (loaded from Task 1 output)
    PATIENT_ID_ON_TARGET = get_target_patient_id()
    if not PATIENT_ID_ON_TARGET:
        print("Could not load target patient ID. Exiting.")
        exit()

    print(f"Using cloned target patient: Patient/{PATIENT_ID_ON_TARGET}")

    print(" 1. Checking OpenEMR ")
    # Try to pull an existing Procedure from OpenEMR for this patient
    procedure_data = check_openemr_procedure(SOURCE_PATIENT_ID)

    print("\n 2. Preparing Data ")
    # Decide whether to use existing Procedure or template
    if not procedure_data:
        print("No existing procedure found. Loading from local JSON template...")
        procedure_data = prepare_procedure_payload(PATIENT_ID_ON_TARGET)
    else:
        print("Using existing procedure from OpenEMR")
        # If using existing data, just change the subject reference to the target patient
        procedure_data['subject']['reference'] = f"Patient/{PATIENT_ID_ON_TARGET}"

    print("\n 3. Posting to Target Server")
    # If we have a Procedure resource ready, send it to the target server
    if procedure_data:
        new_id = post_procedure_to_target(procedure_data)

        # If posting worked and we have a new ID, verify by reading it back
        if new_id:
            get_EHR_procedure()
            print("\nTASK 4 COMPLETE")
    else:
        print("Failed to prepare procedure data.")