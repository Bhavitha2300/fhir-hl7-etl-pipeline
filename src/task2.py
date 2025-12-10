# Make HTTP requests to FHIR / Hermes APIs
import requests

# Read and write JSON files
import json

# Work with file paths reliably across systems
from pathlib import Path


# OpenEMR (source FHIR server)
OPENEMR_URL = "https://in-info-web20.luddy.indianapolis.iu.edu/apis/default/fhir"

# Primary Care FHIR Server (target for writing new resources)
TARGET_URL = "http://159.203.105.138:8080/fhir"

# Hermes SNOMED-CT terminology server
HERMES_URL = "http://159.203.121.13:8080/v1/snomed"


# Standard FHIR headers used when sending POST requests to the target server
HEADERS_FHIR = {"Accept": "application/fhir+json", "Content-Type": "application/fhir+json"}

# Path to local file that stores the access token for OpenEMR
TOKEN_FILE = Path(__file__).parent / "data" / "access_token.json"

# Directory where output JSON files will be saved
DATA_DIR = Path(__file__).parent / "data"


# Condition profile URL used when validating against the target server
MY_CONDITION_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-condition-profile"


# Reads the access token from the local JSON file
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


# Builds HTTP headers including the Bearer token for OpenEMR calls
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


# Retrieves all Condition resources for a given patient from OpenEMR
def get_patient_conditions(patient_id):
    url = f'{OPENEMR_URL}/Condition?patient={patient_id}'
    print(f"\nSearch Query: GET {url}")
    return requests.get(url, headers=get_headers())


# Looks up a SNOMED CT concept in Hermes and returns a human-readable name
def get_concept_name_hermes(concept_id):
    url = f'{HERMES_URL}/concepts/{concept_id}/extended'
    print(f"Fetching details for Child ID: {concept_id}")

    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()

            # First try preferredDescription term
            term = data.get('preferredDescription', {}).get('term')

            # If missing, fall back to pt (preferred term)
            if not term:
                term = data.get('pt', {}).get('term')

            # If still missing, fall back to fsn (fully specified name)
            if not term:
                term = data.get('fsn', {}).get('term')

            # Return resolved term or 'Unknown Term' if nothing worked
            return term if term else "Unknown Term"
        else:
            print(f"Error getting concept details: {response.status_code}")
            return "Unknown Term"
    except Exception as e:
        print(f"Error: {e}")
        return "Unknown Term"


# Creates a new child Condition resource on the target FHIR server
def create_child_condition_on_target(patient_id, child_code, child_term):
    url = f"{TARGET_URL}/Condition"

    # Build the Condition JSON with required fields and SNOMED child code
    new_condition = {
        "resourceType": "Condition",
        "category": [{
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/condition-category",
                "code": "encounter-diagnosis",
                "display": "Encounter Diagnosis"
            }]
        }],
        "clinicalStatus": {
            "coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active"}]
        },
        "verificationStatus": {
            "coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-ver-status", "code": "confirmed"}]
        },
        "code": {
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": str(child_code),
                "display": child_term
            }]
        },
        "subject": {
            "reference": f"Patient/{patient_id}"
        },
        "severity": {
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "6736007",
                "display": "Moderate"
            }]
        },
        "bodySite": [{
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "28040000",
                "display": "Structure of gingiva"
            }],
            "text": "Gums"
        }],
        "onsetDateTime": "2024-02-20"
    }
    return requests.post(url, headers=HEADERS_FHIR, json=new_condition)


# Sends a resource to the $validate endpoint on the target server using a specific profile
def validate_resource(resource_type, resource_json, profile_url):
    url = f'{TARGET_URL}/{resource_type}/$validate'
    resource_json["meta"] = {"profile": [profile_url]}
    params = {"profile": profile_url}
    return requests.post(url, headers=HEADERS_FHIR, params=params, json=resource_json)


# Verifies parent condition in OpenEMR, resolves child SNOMED via Hermes,
# and creates + validates child Condition on the target FHIR server.
if __name__ == "__main__":
    # Load access token before making OpenEMR API calls
    token = get_access_token_from_file()
    if not token:
        print("Token missing. Exiting.")
        exit()

    print("\nTASK 2: CHILD TERM ETL\n")

    # Patient ID in OpenEMR for whom we check the gingivitis parent condition
    SOURCE_PATIENT_ID = "9d035959-3279-4692-a257-28ad99eb7a0d"

    # SNOMED code for parent condition (gingivitis)
    SOURCE_CONDITION_CODE = "66383009"

    # SNOMED child code (acute gingivitis)
    TARGET_CHILD_ID = "31642005"

    # Cloned patient ID on the target FHIR server (loaded from Task 1 output)
    PATIENT_ID_ON_TARGET = get_target_patient_id()
    if not PATIENT_ID_ON_TARGET:
        print("Could not load target patient ID. Exiting.")
        exit()

    print(f"Using cloned target patient: Patient/{PATIENT_ID_ON_TARGET}")

    print("1. Verifying Source Condition")
    # Get all conditions for the source patient from OpenEMR
    r = get_patient_conditions(SOURCE_PATIENT_ID)

    # Flag to track whether the parent condition exists in source
    found_target = False
    if r.status_code == 200:
        # Get list of condition entries
        entries = r.json().get('entry', [])
        print(f"Found {len(entries)} conditions for source patient.")

        # Loop through each condition and check SNOMED codes
        for entry in entries:
            code = entry['resource']['code']['coding'][0]['code']
            if code == SOURCE_CONDITION_CODE:
                found_target = True
                break

    # If parent gingivitis is not present, stop the pipeline
    if not found_target:
        print(f"Source condition {SOURCE_CONDITION_CODE} not found. Exiting.")
        exit()
    print(f"Verified source condition: {SOURCE_CONDITION_CODE} (Gingivitis)")

    print("\n 2. Finding Child Term ")

    print(f"Directly querying Hermes for Child ID: {TARGET_CHILD_ID}")

    # Resolve child SNOMED term name using Hermes
    child_term = get_concept_name_hermes(TARGET_CHILD_ID)

    # Continue only if Hermes returned a valid term
    if child_term != "Unknown Term":
        print(f"Automatically resolved child name: {child_term}")

        print("\n 3. Creating Child Condition on Target ")

        # Create the child condition on the target FHIR server
        r_cond = create_child_condition_on_target(PATIENT_ID_ON_TARGET, TARGET_CHILD_ID, child_term)

        # Check if target server successfully created the Condition
        if r_cond.status_code == 201:
            # Get the created Condition resource from target
            new_cond_resource = r_cond.json()
            new_cond_id = new_cond_resource['id']
            print(f"Created Condition/{new_cond_id}")

            print("\n 4. Validation")
            print("Validating child condition...")

            # Validate the new child condition against the custom profile
            r_val = validate_resource("Condition", new_cond_resource, MY_CONDITION_PROFILE)
            print(f"Validation status: {r_val.status_code}")

            # Report validation success or failure
            if r_val.status_code == 200:
                print("Validation successful")
            else:
                print(f"Validation response: {r_val.text}")

            # Try to save the created child condition JSON to local file
            try:
                with open(DATA_DIR / "task2_child.json", "w") as f:
                    json.dump(new_cond_resource, f, indent=4)
                print("Saved src/data/task2_child.json")
                print("\nTASK 2 COMPLETE")
                print("Run validation_2.py to validate this file.")
            except Exception as e:
                print(f"Error saving file: {e}")
        else:
            print(f"Error creating condition: {r_cond.status_code}")
            print(f"Response: {r_cond.text}")
    else:
        print("Failed to resolve child term name from Hermes.")