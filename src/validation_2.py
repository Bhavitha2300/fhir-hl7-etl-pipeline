import requests
import json
from pathlib import Path

# CONFIGURATION
# Ensure this path finds your 'data' folder relative to this script
DATA_DIR = Path(__file__).parent / "data"
TARGET_URL = "http://159.203.105.138:8080/fhir"
HEADERS_FHIR = {"Accept": "application/fhir+json", "Content-Type": "application/fhir+json"}

# Custom profile for validation (Child Condition)
MY_CONDITION_PROFILE = "http://159.203.105.138:8080/fhir/StructureDefinition/my-condition-profile"


def validate_resource(filename, profile_url):
    """Reads a local JSON file and validates it against a profile on the server."""
    file_path = DATA_DIR / filename

    if not file_path.exists():
        print(f"Error: File {filename} not found at {file_path}")
        print("Make sure you ran Task 2 ETL first!")
        return

    print(f"\n Validating {filename} ")

    try:
        with open(file_path, "r") as f:
            resource = json.load(f)

        # Ensure meta profile is set
        resource["meta"] = {"profile": [profile_url]}

        url = f"{TARGET_URL}/Condition/$validate"
        params = {"profile": profile_url}

        response = requests.post(url, headers=HEADERS_FHIR, params=params, json=resource)

        print(f"Validation Status: {response.status_code}")

        # Print report
        outcome = response.json()
        issues = outcome.get('issue', [])

        if issues:
            # Print the first issue to confirm it ran
            print("Validation Report (First Issue):")
            print(json.dumps(issues[0], indent=2))
        else:
            print("Validation Successful (No issues returned).")

    except Exception as e:
        print(f"Validation Error: {e}")


if __name__ == "__main__":
    print("Starting Task 2 Validation")

    # Validate the child condition created in Task 2
    validate_resource("task2_child.json", MY_CONDITION_PROFILE)

    print("\n Validation Completed ")