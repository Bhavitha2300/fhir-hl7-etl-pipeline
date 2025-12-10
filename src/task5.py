import requests
import json
from pathlib import Path
from hl7apy.core import Message
from datetime import datetime

# CONFIGURATION

# FHIR base URLs
OPENEMR_URL = "https://in-info-web20.luddy.indianapolis.iu.edu/apis/default/fhir"
HERMES_URL = "http://159.203.121.13:8080/v1/snomed"

# Local files
TOKEN_FILE = Path(__file__).parent / "data" / "access_token.json"
DATA_DIR = Path(__file__).parent / "data"
HL7_OUTPUT_FILE = DATA_DIR / "task5_adt_message.txt"

# Make sure data directory exists
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Priority SNOMED CT code (COVID-19 disorder)
PRIORITY_SNOMED = "840539006"


# AUTHENTICATION

def get_access_token_from_file():
    """Read OAuth access token from local JSON file."""
    if not TOKEN_FILE.exists():
        print("Error: access_token.json file not found.")
        return None
    try:
        with open(TOKEN_FILE, "r") as f:
            return json.load(f).get("access_token")
    except Exception as e:
        print(f"Error reading token file: {e}")
        return None


def get_headers():
    """Build HTTP headers with bearer token for FHIR calls."""
    access_token = get_access_token_from_file()
    if not access_token:
        return None
    return {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/fhir+json",
        "Content-Type": "application/fhir+json",
    }


# FHIR EXTRACT HELPERS

def get_patient_by_id(patient_id: str):
    """Fetch a Patient resource from OpenEMR by ID."""
    url = f"{OPENEMR_URL}/Patient/{patient_id}"
    print(f"\n[GET] {url}")
    r = requests.get(url, headers=get_headers())
    if r.status_code == 200:
        return r.json()
    print(f"Error fetching patient: {r.status_code}")
    return None


def get_patient_conditions(patient_id: str):
    """Fetch all Condition resources for a patient."""
    url = f"{OPENEMR_URL}/Condition?patient={patient_id}"
    print(f"[GET] {url}")
    r = requests.get(url, headers=get_headers())
    if r.status_code == 200:
        return r.json()
    print(f"Error fetching conditions: {r.status_code}")
    return None


def get_patient_encounters(patient_id: str):
    """Fetch most recent Encounter for patient (for PV1 location)."""
    url = f"{OPENEMR_URL}/Encounter?patient={patient_id}&_sort=-date"
    print(f"[GET] {url}")
    r = requests.get(url, headers=get_headers())
    if r.status_code == 200:
        return r.json()
    print(f"Error fetching encounters: {r.status_code}")
    return None


# SNOMED / ICD-10 CROSSMAPPING

def lookup_snomed_term(concept_id: str) -> str | None:
    """
    Get a human-readable SNOMED term from Hermes.
    Tries preferred term, then FSN, then returns None.
    """
    try:
        url = f"{HERMES_URL}/concepts/{concept_id}/extended"
        print(f"   [SNOMED] {url}")
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            print(f"   [SNOMED] Error {r.status_code}")
            return None

        data = r.json()
        # Try preferred term (pt.term)
        term = (
            data.get("pt", {}) or {}
        ).get("term")

        # Fallback: preferredDescription.term
        if not term:
            term = (data.get("preferredDescription", {}) or {}).get("term")

        # Fallback: fully specified name
        if not term:
            term = (data.get("fsn", {}) or {}).get("term")

        return term
    except Exception as e:
        print(f"   [SNOMED] Lookup error: {e}")
        return None


def get_icd10_mapping(snomed_code: str) -> dict | None:
    """
    Use Hermes SNOMED API to map a SNOMED CT code to ICD-10.
    Returns {'code': ..., 'display': ...} or None.
    """
    print(f"   [Mapping] SNOMED {snomed_code} → ICD-10 via Hermes")

    try:
        # 447562003 = SNOMED → ICD-10(-CM) complex map reference set
        url = f"{HERMES_URL}/concepts/{snomed_code}/map/447562003"
        print(f"   [API] {url}")
        r = requests.get(url, timeout=10)

        if r.status_code != 200:
            print(f"   [Mapping] Status {r.status_code}")
            return None

        data = r.json()

        # Normalize to list of mapping rows
        if isinstance(data, dict):
            mappings = [data]
        elif isinstance(data, list):
            mappings = data
        else:
            print("   [Mapping] Unexpected response format.")
            return None

        if not mappings:
            print("   [Mapping] No mapping entries.")
            return None

        # Take the first row that has a mapTarget
        for row in mappings:
            icd_code = str(row.get("mapTarget", "")).strip()
            icd_name = str(row.get("mapTargetName", "")).strip()
            if icd_code:
                print(f"   ✓ Selected mapping: {icd_code} ({icd_name or 'no label'})")
                return {
                    "code": icd_code,
                    "display": icd_name or icd_code,
                }

        print("   [Mapping] No valid mapTarget values.")
        return None

    except Exception as e:
        print(f"   [Mapping] Error: {e}")
        return None


# HL7 UTILS
def format_hl7_date(date_string: str) -> str:
    """Convert FHIR date / datetime into HL7 YYYYMMDD."""
    try:
        if "T" in date_string:
            dt = datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        else:
            dt = datetime.strptime(date_string, "%Y-%m-%d")
        return dt.strftime("%Y%m%d")
    except Exception:
        # Fallback: now, date only
        return datetime.now().strftime("%Y%m%d")


def format_hl7_ts() -> str:
    """Return current timestamp in HL7 YYYYMMDDHHMMSS format."""
    return datetime.now().strftime("%Y%m%d%H%M%S")


# HL7 MESSAGE GENERATION

def create_adt_message(patient_data: dict,
                       condition_data: dict,
                       encounter_data: dict | None = None) -> Message:
    """
    Build an HL7 v2.5 ADT^A01 message with:
    - MSH, EVN, PID, PV1 from FHIR data
    - DG1 using SNOMED 840539006 mapped automatically to ICD-10
    """

    msg = Message("ADT_A01", version="2.5")

    # MSH (Message Header)
    msg.msh.msh_3 = "OpenEMR"          # Sending Application
    msg.msh.msh_4 = "IU_FHIR_Server"   # Sending Facility
    msg.msh.msh_5 = "HL7_Processor"    # Receiving Application
    msg.msh.msh_6 = "Target_System"    # Receiving Facility
    msg.msh.msh_7 = format_hl7_ts()    # Date/Time of Message
    msg.msh.msh_9 = "ADT^A01^ADT_A01"  # Message Type
    msg.msh.msh_10 = f"MSG{format_hl7_ts()}"  # Message Control ID
    msg.msh.msh_11 = "P"               # Processing ID (Production)
    msg.msh.msh_12 = "2.5"             # HL7 Version

    # EVN (Event)
    msg.evn.evn_1 = "A01"              # Admit/Visit Notification
    msg.evn.evn_2 = format_hl7_ts()    # Event timestamp

    # PID (Patient Identification)
    msg.pid.pid_1 = "1"
    msg.pid.pid_3 = f"{patient_data.get('id', 'UNKNOWN')}^^^OpenEMR^MR"
    # name
    name = (patient_data.get("name") or [{}])[0]
    family = name.get("family", "")
    given = ""
    if name.get("given"):
        given = name["given"][0]
    msg.pid.pid_5 = f"{family}^{given}"

    # birth date + gender
    if patient_data.get("birthDate"):
        msg.pid.pid_7 = format_hl7_date(patient_data["birthDate"])

    gender_map = {"male": "M", "female": "F", "other": "O", "unknown": "U"}
    msg.pid.pid_8 = gender_map.get(patient_data.get("gender", "unknown").lower(), "U")

    # address
    addr = (patient_data.get("address") or [{}])[0]
    line = ""
    if addr.get("line"):
        line = addr["line"][0]
    city = addr.get("city", "")
    state = addr.get("state", "")
    zip_code = addr.get("postalCode", "")
    msg.pid.pid_11 = f"{line}^^{city}^{state}^{zip_code}"

    # PV1 (Patient Visit)
    msg.pv1.pv1_1 = "1"

    # Defaults if we cannot read an Encounter
    patient_class = "O"                            # Outpatient
    location_str = "CLINIC^^^Outpatient Clinic"    # Assigned patient location
    admit_type = "EL"                              # Elective
    admit_ts = format_hl7_ts()

    if encounter_data and encounter_data.get("entry"):
        print("\n[Encounter] Using Encounter to fill PV1...")
        try:
            enc = encounter_data["entry"][0]["resource"]

            # Map Encounter.class.code to PV1-2
            enc_class = enc.get("class", {})
            if isinstance(enc_class, dict):
                code = enc_class.get("code", "O")
                if code in ["IMP", "ACUTE", "NONAC"]:
                    patient_class = "I"
                elif code in ["EMER", "SS"]:
                    patient_class = "E"
                else:
                    patient_class = "O"

            # Use first location display as department
            locs = enc.get("location", [])
            if locs:
                loc_ref = locs[0].get("location", {})
                display = loc_ref.get("display", "Outpatient Clinic")
                parts = display.split("-")
                if len(parts) >= 2:
                    facility = parts[0].strip()
                    department = parts[1].strip()
                    location_str = f"{facility}^^^{department}"
                else:
                    location_str = f"CLINIC^^^{display}"

            # Use period.start as admit date if present
            period = enc.get("period", {})
            if period.get("start"):
                admit_ts = format_hl7_date(period["start"])

        except Exception as e:
            print(f"   [Encounter] Warning, using defaults: {e}")
    else:
        print("\n[Encounter] No encounter data, using default PV1 values")

    msg.pv1.pv1_2 = patient_class
    msg.pv1.pv1_3 = location_str
    msg.pv1.pv1_4 = admit_type
    msg.pv1.pv1_44 = admit_ts

    # DG1 (Diagnosis)
    final_diag = None

    if condition_data:
        entries = condition_data.get("entry", [])
        print(f"\n[Diagnosis] Found {len(entries)} Condition resource(s).")
        print(f"[Diagnosis] Looking for SNOMED {PRIORITY_SNOMED} (COVID-19)...")

        for entry in entries:
            resource = entry.get("resource", {})
            codings = resource.get("code", {}).get("coding", [])
            for coding in codings:
                code = coding.get("code")
                system = coding.get("system", "")
                if system == "http://snomed.info/sct" and code == PRIORITY_SNOMED:
                    # Get SNOMED text from Condition or Hermes
                    snomed_desc = coding.get("display") or lookup_snomed_term(PRIORITY_SNOMED)

                    # Get ICD-10 mapping from Hermes
                    mapping = get_icd10_mapping(PRIORITY_SNOMED)
                    if mapping:
                        final_diag = {
                            "snomed_code": PRIORITY_SNOMED,
                            "snomed_display": snomed_desc or "Disease caused by SARS-CoV-2",
                            "icd_code": mapping["code"],
                            "icd_display": mapping["display"],
                        }
                    break
            if final_diag:
                break

    if final_diag:
        dg1 = msg.add_segment("DG1")
        dg1.dg1_1 = "1"  # Set ID
        dg1.dg1_2 = "ICD10"  # Diagnosis Coding Method
        # DG1-3: code^text^coding system (I10 for ICD-10)
        dg1.dg1_3 = (
            f"{final_diag['icd_code']}^{final_diag['icd_display']}^I10^"
            f"{final_diag['snomed_code']}^{final_diag['snomed_display']}^SCT"
        )

        # DG1-4: diagnosis description (human readable)
        dg1.dg1_4 = final_diag["icd_display"]

        # DG1-5: diagnosis datetime
        dg1.dg1_5 = format_hl7_ts()

        # DG1-6: diagnosis type (F = Final)
        dg1.dg1_6 = "F"

        print("\n======== DIAGNOSIS SEGMENT ========")
        print(f"SNOMED: {final_diag['snomed_code']} - {final_diag['snomed_display']}")
        print(f"ICD-10: {final_diag['icd_code']} - {final_diag['icd_display']}")
        print("===================================")
    else:
        print("\n[Diagnosis] No mappable COVID-19 diagnosis found. DG1 not created.")

    return msg


# MAIN

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("HL7 v2.5 ADT^A01 MESSAGE GENERATOR")
    print("SNOMED 840539006 → ICD-10 (Hermes mapping)")
    print("=" * 60)

    token = get_access_token_from_file()
    if not token:
        print("Error: access token not found.")
        exit(1)

    SOURCE_PATIENT_ID = "9d035959-3279-4692-a257-28ad99eb7a0d"

    print(f"\n[Step 1] Fetching Patient/{SOURCE_PATIENT_ID}...")
    patient = get_patient_by_id(SOURCE_PATIENT_ID)

    print("\n[Step 2] Fetching Conditions...")
    conditions = get_patient_conditions(SOURCE_PATIENT_ID)

    print("\n[Step 3] Fetching Encounters...")
    encounters = get_patient_encounters(SOURCE_PATIENT_ID)

    if patient and conditions:
        print("\n[Step 4] Building HL7 ADT^A01 message...")
        hl7_msg = create_adt_message(patient, conditions, encounters)

        hl7_str = hl7_msg.to_er7()
        with open(HL7_OUTPUT_FILE, "w") as f:
            f.write(hl7_str)

        print(f"\n✓ HL7 message saved to {HL7_OUTPUT_FILE}")
        print("\nHL7 MESSAGE")
        print(hl7_str)

    else:
        print("\nError: Could not fetch required FHIR data.")
        if not patient:
            print(" - Patient fetch failed.")
        if not conditions:
            print(" - Condition fetch failed.")
        exit(1)