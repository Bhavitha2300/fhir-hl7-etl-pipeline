import requests
import json
from pathlib import Path

# CONFIGURATION
# Folder where patient.json and condition.json are stored
data_dir = Path(__file__).parent / "data"

# Target Primary Care server
FHIR_SERVER_URL = "http://159.203.105.138:8080/fhir"

# Custom profiles required for resource validation
MY_PATIENT_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-patient-profile"
MY_CONDITION_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-condition-profile"


def validate_resource(file_name, resource_type, profile_url):
    """
    Load a Patient/Condition JSON file, attach its profile metadata,
    and send it to the FHIR server for validation.
    """
    file_path = data_dir / f"{file_name}.json"

    # Make sure the file exists before validating
    if not file_path.exists():
        print(f"Error: File {file_name}.json not found at {file_path}")
        return

    print(f"\n--- Validating {file_name}.json as {resource_type} ---")

    try:
        # Read the saved resource output file
        with open(file_path, "r") as f:
            resource = json.load(f)

        # Add required meta.profile field before validation
        resource["meta"] = {"profile": [profile_url]}

        # Send POST request to FHIR $validate endpoint
        response = requests.post(
            f"{FHIR_SERVER_URL}/{resource_type}/$validate",
            headers={"Content-Type": "application/fhir+json", "Accept": "application/fhir+json"},
            params={"profile": profile_url},
            json=resource
        )

        print(f"Status: {response.status_code}")

        # Show validation outcome details (first issue if present)
        outcome = response.json()
        issues = outcome.get('issue', [])
        if issues:
            print("Validation Result:", json.dumps(issues[0], indent=2))
        else:
            print("Validation Successful.")

    except Exception as e:
        print(f"An error occurred: {e}")

# RUN VALIDATION
if __name__ == '__main__':
    # 1. Validate the Patient
    validate_resource("patient", "Patient", MY_PATIENT_PROFILE)

    # 2. Validate the Condition
    validate_resource("condition", "Condition", MY_CONDITION_PROFILE)

    print("\n Validation Completed ")