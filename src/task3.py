# Use this to call the OpenEMR and target FHIR servers over HTTP
import requests

# Use this to read and write JSON files (token, templates, responses)
import json

# Use this to build file paths like data/access_token.json safely
from pathlib import Path

# Use this to add the current date/time into the Observation
import datetime


# Base URL for the OpenEMR FHIR server (our source system)
OPENEMR_URL = "https://in-info-web20.luddy.indianapolis.iu.edu/apis/default/fhir"

# Base URL for the target FHIR server (where we create new resources)
TARGET_URL = "http://159.203.105.138:8080/fhir"


# Standard FHIR headers so the server knows we send/expect FHIR JSON
HEADERS_FHIR = {"Accept": "application/fhir+json", "Content-Type": "application/fhir+json"}

# Path to the local file that stores the OpenEMR access token
TOKEN_FILE = Path(__file__).parent / "data" / "access_token.json"

# Directory where we keep local JSON files (templates, saved IDs, etc.)
DATA_DIR = Path(__file__).parent / "data"


# Read the OpenEMR access token from the local JSON file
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


# Build HTTP headers that include the Bearer token for OpenEMR requests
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


# Extract step: check if OpenEMR already has a BP panel Observation (LOINC 85354-9) for this patient
def check_openemr_for_observation(source_patient_id):
    url = f'{OPENEMR_URL}/Observation?patient={source_patient_id}&code=85354-9'
    print(f"\nSearch Query: GET {url}")

    try:
        # Call OpenEMR to search for BP observations for this patient
        response = requests.get(url, headers=get_headers())
        if response.status_code == 200:
            bundle = response.json()
            total = bundle.get('total', 0)
            print(f"Found {total} existing BP observations on OpenEMR.")
            # If at least one exists, reuse the first one as our starting resource
            if total > 0:
                return bundle['entry'][0]['resource']
            # If none exist, we will fall back to our local template
            return None
        else:
            print(f"OpenEMR check failed (Status {response.status_code}). Assuming none exist.")
            return None
    except Exception as e:
        print(f"Connection error checking OpenEMR: {e}")
        return None


# Transform step: read the local Observation template and customize it for the target patient
def prepare_observation_payload(target_patient_id):
    try:
        # Define the path to the local observation template JSON
        file_path = DATA_DIR / "observation_task3.json"
        if not file_path.exists():
            print(f"Error: {file_path} not found.")
            return None

        # Load the template Observation from disk
        with open(file_path, 'r') as f:
            observation = json.load(f)

        # Point the observation's subject to the target patient
        observation['subject']['reference'] = f"Patient/{target_patient_id}"

        # Use the current timestamp as the effectiveDateTime
        observation['effectiveDateTime'] = datetime.datetime.now().isoformat()

        return observation
    except Exception as e:
        print(f"Error preparing observation JSON: {e}")
        return None


# Load step: post the Observation resource to the target FHIR server
def post_observation_to_target(observation_json):
    url = f"{TARGET_URL}/Observation"
    print(f"\nPOST Sending Observation to {url}...")

    try:
        # Make sure we don't carry over the source server's id or meta onto the new server
        if "id" in observation_json:
            del observation_json["id"]
        if "meta" in observation_json:
            del observation_json["meta"]

        # Send the Observation to the target server
        response = requests.post(url, headers=HEADERS_FHIR, json=observation_json)

        # If created successfully, the server returns 201 and the new resource body
        if response.status_code == 201:
            new_obs = response.json()
            obs_id = new_obs.get("id")
            print(f"Successfully created Observation! ID: {obs_id}")

            # save ID for verification
            if obs_id:
                with open(DATA_DIR / "observation_id.txt", "w") as f:
                    f.write(obs_id)

            return obs_id
        else:
            print(f"Failed to create observation: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"Error posting to target: {e}")
        return None


# Main ETL flow: try to reuse an existing BP observation, otherwise use template,
# then load the final version into the target server
if __name__ == "__main__":
    # Make sure we have a valid token before doing anything
    token = get_access_token_from_file()
    if not token:
        print("Token missing. Exiting.")
        exit()

    print("\nTASK 3: OBSERVATION ETL\n")

    # This is the patient in the OpenEMR (source system)
    SOURCE_PATIENT_ID = "9d035959-3279-4692-a257-28ad99eb7a0d"

    # Cloned patient ID on the target FHIR server (loaded from Task 1 output)
    PATIENT_ID_ON_TARGET = get_target_patient_id()
    if not PATIENT_ID_ON_TARGET:
        print("Could not load target patient ID. Exiting.")
        exit()

    print(f"Using cloned target patient: Patient/{PATIENT_ID_ON_TARGET}")


    # Extract phase: check if OpenEMR already has a BP Observation for this patient
    obs_data = check_openemr_for_observation(SOURCE_PATIENT_ID)

    # Transform phase: either build from template or adjust existing observation
    if not obs_data:
        print("Creating new observation from local template...")
        obs_data = prepare_observation_payload(PATIENT_ID_ON_TARGET)
    else:
        print("Using existing OpenEMR data (updating patient link)...")
        # Just re-point the subject reference to the cloned patient on the target server
        obs_data['subject']['reference'] = f"Patient/{PATIENT_ID_ON_TARGET}"

    # Load phase: send the observation JSON to the target FHIR server
    if obs_data:
        final_id = post_observation_to_target(obs_data)

        if final_id:
            with open(DATA_DIR / "observation_id.txt", "r") as f:
                obs_id = f.read().strip()

            # Build the URL to retrieve the specific Observation resource
            url = f'{TARGET_URL}/Observation/{obs_id}'
            response = requests.get(url, headers=HEADERS_FHIR)
            print(f"\nVerify GET {response.url}")

            print("\nTASK 3 COMPLETE")
        else:
            print("Could not prepare observation data.")