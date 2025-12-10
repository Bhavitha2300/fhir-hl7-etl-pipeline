# Import library for making HTTP API requests
import requests
import json
from pathlib import Path

#Import random number generator for patient identifiers
import random


# Store the base URL for OpenEMR FHIR API where source data is retrieved from
OPENEMR_URL = "https://in-info-web20.luddy.indianapolis.iu.edu/apis/default/fhir"

# Store the base URL for target Primary Care EHR FHIR API where new cloned patient and condition will be created
TARGET_URL = "http://159.203.105.138:8080/fhir"

# Store the base URL for Hermes terminology server to look up SNOMED CT relationships
HERMES_URL = "http://159.203.121.13:8080/v1/snomed"


# Define FHIR headers for GET and POST requests, including JSON support
HEADERS_FHIR = {"Accept": "application/fhir+json", "Content-Type": "application/fhir+json"}

# Store file path of access_token.json for authentication
TOKEN_FILE = Path(__file__).parent / "data" / "access_token.json"

# Store output data directory for saving cloned JSON resources
DATA_DIR = Path(__file__).parent / "data"


# Store optional custom profile URL for patient validation (not used in code)
MY_PATIENT_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-patient-profile"

# Store optional custom profile URL for condition validation (not used in code)
MY_CONDITION_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-condition-profile"


# Define a function to retrieve access token from local JSON file
def get_access_token_from_file():
    # Check if token file physically exists
    if not TOKEN_FILE.exists():
        print("Error: access_token.json file not found.")
        return None
    try:
        # Open token file to read its contents
        with open(TOKEN_FILE, 'r') as json_file:
            # Convert text to python dictionary
            json_data = json.load(json_file)
            # Return the OAuth access token string
            return json_data.get("access_token")
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error reading access token from file: {e}")
        return None


# Define function to build headers for authenticated API requests
def get_headers():
    # Retrieve access token from file
    access_token = get_access_token_from_file()
    # Handle missing token
    if not access_token:
        print("Error: Could not retrieve access token.")
        return None

    # Create and return standard FHIR headers with Authorization field
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/fhir+json",
        "Content-Type": "application/fhir+json"
    }
    return headers


# Define function to search OpenEMR patients by last name and gender
def search_patient_by_name_gender(name_string, gender):
    # Build FHIR query URL using given search parameters
    url = f'{OPENEMR_URL}/Patient?family={name_string}&gender={gender}'
    print(f"\nSearch Query: GET {url}")
    # Call OpenEMR API and return the response
    response = requests.get(url=url, headers=get_headers())
    return response


# Define function to retrieve a single patient using its unique ID
def get_patient_by_id(resource_id):
    # Build GET URL for a specific patient resource
    url = f'{OPENEMR_URL}/Patient/{resource_id}'
    # Make API request to OpenEMR and return the response
    response = requests.get(url=url, headers=get_headers())
    return response


# Define function to retrieve all clinical conditions for a patient from OpenEMR
def search_condition(patient_resource_id):
    # Build URL to search conditions based on patient reference
    url = f'{OPENEMR_URL}/Condition?patient={patient_resource_id}'
    # Make API request
    response = requests.get(url=url, headers=get_headers())
    return response


# Define function to retrieve a concept and its parent relationships from Hermes terminology server
def find_parent_concept_hermes(concept_id):
    # Build extended API URL
    url = f'{HERMES_URL}/concepts/{concept_id}/extended'
    # Make terminology request
    response = requests.get(url)
    return response


# Define function to convert SNOMED CT concept into a readable medical term
def get_concept_name_hermes(concept_id):
    # Build terminology request URL
    url = f'{HERMES_URL}/concepts/{concept_id}/extended'
    try:
        # Send GET request to Hermes
        response = requests.get(url)
        # Handle successful response
        if response.status_code == 200:
            # Convert JSON into dictionary
            data = response.json()

            # Try preferred term if available
            term = data.get('pt', {}).get('term')

            # Try alternate preferredDescription if primary unavailable
            if not term:
                term = data.get('preferredDescription', {}).get('term')

            # Try fully specified name if still missing
            if not term:
                term = data.get('fsn', {}).get('term')

            # Return readable term if found
            if term:
                return term

        # If term cannot be resolved, return Unknown
        return "Unknown Term"
    except Exception:
        return "Unknown Term"


# Define function to enrich patient addresses by adding a district field
def transform_address(source_addresses):
    """
    Transform and normalize Patient.address objects during ETL:
    - Safely handle missing address fields
    - Add a default 'district' of 'Middlesex' if not present
    - Build a human-readable text field for each address
    """
    clean_addresses = []

    # If no addresses were provided, return an empty list instead of failing
    if not source_addresses:
        return []

    for addr in source_addresses:
        # Safely extract street lines
        line_list = addr.get("line", [])
        line = line_list[0] if line_list else ""

        # Pull individual address elements
        city = addr.get("city", "")
        state = addr.get("state", "")
        postal = addr.get("postalCode", "")

        # If the district/region isn't provided, default to "Middlesex"
        district = addr.get("district", "Middlesex")

        # Create a readable address text for FHIR.text display
        full_text = f"{line} {city}, {district}, {state} {postal}"

        # Build a clean, normalized FHIR Address dictionary
        new_addr = {
            "use": addr.get("use", "home"),
            "line": [line],
            "city": city,
            "district": district,
            "state": state,
            "postalCode": postal,
            "country": addr.get("country", ""),
            "text": full_text
        }

        clean_addresses.append(new_addr)

    return clean_addresses


# Define function to clone patient onto target FHIR server
def create_patient_on_target(source_patient_json):
    # Build target POST endpoint for Patient
    url = f"{TARGET_URL}/Patient"

    # Transform address before cloning
    transformed_address = transform_address(source_patient_json.get("address"))

    # Generate random official identifier for cloned patient
    patient_id_number = str(random.randint(10000, 99999))

    # Construct a new valid FHIR Patient JSON object
    new_patient = {
        "resourceType": "Patient",
        "active": True,
        "identifier": [{
            "use": "official",
            "system": "http://hospital.example.org/patients",
            "value": patient_id_number
        }],
        "name": source_patient_json.get("name"),
        "gender": source_patient_json.get("gender"),
        "birthDate": source_patient_json.get("birthDate"),
        "address": transformed_address,
        "deceasedBoolean": False
    }

    # Submit POST request and return server response
    return requests.post(url, headers=HEADERS_FHIR, json=new_patient)


# Define function to clone gingivitis condition for newly cloned patient
def create_condition_on_target(patient_id, parent_code, parent_term):
    # Build target POST endpoint for Condition
    url = f"{TARGET_URL}/Condition"

    # Construct valid FHIR Condition JSON object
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
                "code": str(parent_code),
                "display": parent_term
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
        "onsetDateTime": "2024-01-15"
    }

    # Make POST request to target FHIR server
    return requests.post(url, headers=HEADERS_FHIR, json=new_condition)


# -------------------- MAIN PROGRAM EXECUTION --------------------
# Ensure script runs only when directly executed
if __name__ == "__main__":
    # Load access token before making secure API calls
    token = get_access_token_from_file()

    # Exit program if token missing
    if not token:
        print("Token missing. Exiting.")
        exit()

    print("\n1. Search and select patient")

    # Execute patient search using lastname and gender filter
    r = search_patient_by_name_gender("Kuvalis", "male")

    # Variable to hold Samuel’s selected FHIR Patient JSON
    source_patient = None

    # Validate API request for patient search
    if r.status_code == 200:
        # Convert bundle JSON into Python dictionary
        bundle = r.json()

        # Extract entry list containing FHIR Patient resources
        entries = bundle.get('entry', [])
        print(f"Search found {len(entries)} matches.")
        print("-" * 60)

        # Loop through all found patients
        for entry in entries:
            # Navigate to actual patient resource block
            pt = entry['resource']

            # Capture patient ID
            pid = pt.get('id', 'N/A')

            # Extract structured name details
            name_info = pt.get('name', [{}])[0]
            given = name_info.get('given', ['Unknown'])[0]
            family = name_info.get('family', 'Unknown')
            full_name = f"{given} {family}"

            # Extract gender and birthdate fields
            gender = pt.get('gender', 'N/A')
            dob = pt.get('birthDate', 'N/A')

            print(f"ID: {pid:<38} | Name: {full_name:<20} | {gender} | {dob}")

            # Identify Samuel from search results
            if given == "Samuel":
                source_patient = pt

        print("-" * 60)

        # Validate if Samuel was located successfully
        if source_patient:
            print(f"Selected patient: Samuel Kuvalis (ID: {source_patient['id']})")
        else:
            print("Samuel Kuvalis not found in search results.")
            exit()
    else:
        print(f"Error searching patient: {r.status_code}")
        exit()

    print("\n2. Retrieve conditions")

    # Retrieve conditions of Samuel from OpenEMR
    r = search_condition(source_patient['id'])

    # SNOMED CT code for gingivitis
    target_code = "66383009"

    # Initialize flag tracking whether gingivitis is present
    found_target = False

    # Validate condition retrieval request
    if r.status_code == 200:
        # Extract condition entries from response bundle
        entries = r.json().get('entry', [])
        print(f"Found {len(entries)} conditions. Listing all condition codes:")
        print("-" * 30)

        # Loop through all condition records
        for entry in entries:
            # Access actual condition resource
            cond = entry['resource']

            # Extract first SNOMED CT coding block
            coding = cond.get('code', {}).get('coding', [{}])[0]
            code = coding.get('code', 'Unknown')

            print(f"SCTID: {code}")

            # Detect gingivitis among conditions
            if code == target_code:
                found_target = True

        print("-" * 30)

        # Confirm presence of gingivitis condition
        if found_target:
            print(f"Found target condition in list: {target_code} (Gingivitis)")
        else:
            print(f"Target condition {target_code} not found for this patient.")
            exit()
    else:
        print(f"Error getting conditions: {r.status_code}")
        exit()

    print("\n3. Find parent term")

    # Request parent concept metadata from Hermes
    r = find_parent_concept_hermes(target_code)

    # Initialize storage variables
    parent_id = None
    parent_term = "Unknown"

    # Validate Hermes API call
    if r.status_code == 200:
        # Decode JSON into python structure
        data = r.json()

        # Retrieve parent relationships under SNOMED attribute group 116680003
        parents = data.get('directParentRelationships', {}).get('116680003', [])

        # If at least one parent exists, select first one
        if parents:
            parent_id = parents[0]
            print(f"API returned parent ID: {parent_id}")

            # Resolve readable medical name for parent
            parent_term = get_concept_name_hermes(parent_id)
            print(f"Parent name: {parent_term}")
        else:
            print("No parent relationships found.")
            exit()
    else:
        print(f"Error connecting to Hermes: {r.status_code}")
        exit()

    print("\n4. Create resources on target server")

    # Clone patient on target FHIR API
    r_pt = create_patient_on_target(source_patient)

    # Validate patient cloning request
    if r_pt.status_code == 201:
        # Extract stored patient JSON from server response
        new_pt_resource = r_pt.json()

        # Capture assigned resource ID for cloned patient
        new_pt_id = new_pt_resource['id']
        print(f"Created Patient/{new_pt_id}")

        # Create matching cloned condition
        r_cond = create_condition_on_target(new_pt_id, parent_id, parent_term)

        # Validate condition creation
        if r_cond.status_code == 201:
            # Extract stored condition JSON
            new_cond_resource = r_cond.json()

            # Record server-assigned condition ID
            new_cond_id = new_cond_resource['id']
            print(f"Created Condition/{new_cond_id}")

            # Save JSON files for project submission and validation
            try:
                # Save cloned patient JSON to local file
                with open(DATA_DIR / "patient.json", "w") as f:
                    json.dump(new_pt_resource, f, indent=4)
                print("Saved src/data/patient.json")

                # Save cloned condition JSON to local file
                with open(DATA_DIR / "condition.json", "w") as f:
                    json.dump(new_cond_resource, f, indent=4)
                print("Saved src/data/condition.json")
            except Exception as e:
                print(f"Error saving JSON files: {e}")

            print("\nTASK 1 COMPLETE")
            print(f"Save this target Patient ID for next tasks: {new_pt_id}")

        else:
            print(f"Error creating condition: {r_cond.text}")
    else:
        print(f"Error creating patient: {r_pt.text}")