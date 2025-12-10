# FHIR ETL & HL7 Integration Project

This project implements a multi-step ETL (Extract–Transform–Load) pipeline using FHIR APIs and a terminology server, plus generation of an HL7 message.

The workflow uses data from an OpenEMR FHIR server as the source system and a Primary Care EHR FHIR server as the target system. It also integrates with the Hermes terminology server for SNOMED CT and ICD-10 mapping.

---

## Project Overview

The project is organized into a series of coding tasks:

### Task 1 – Parent Condition ETL
- Search for a specific patient in **OpenEMR** using FHIR search parameters (family name + gender)
- Retrieve all Conditions for that patient and verify the presence of gingivitis (SNOMED **66383009**)
- Use the Hermes terminology server to find a **parent** SNOMED concept and its human-readable term
- Clone the patient to the **Primary Care EHR** FHIR server, transforming the address and adding a random identifier
- Create a new Condition on the target server using the **parent** concept and save both resources as:
  - `src/data/patient.json`
  - `src/data/condition.json`
- Validate the cloned Patient and Condition against custom profiles using `$validate`

### Task 2 – Child Condition ETL
- Reuse the same source patient and cloned target patient
- Confirm the source gingivitis Condition (66383009)
- Use Hermes to resolve a **child** SNOMED concept (e.g., acute gingivitis)
- Create a new Condition on the **target** server using the child concept
- Save the resulting resource as `src/data/task2_child.json`
- Validate the child Condition against the custom Condition profile

### Task 3 – Observation ETL (Blood Pressure)
- Check OpenEMR for an existing **Observation** with LOINC **85354-9** (blood pressure panel) for the source patient
- If none exists (or the server errors), load a local `observation_task3.json` template
- Transform the Observation for the **cloned target patient**:
  - Update `subject.reference` to `Patient/{cloned_id}`
  - Set `effectiveDateTime` to the current timestamp
- POST the Observation to the Primary Care FHIR server and (optionally) verify it was created

### Task 4 – Procedure ETL
- Check OpenEMR for existing **Procedure** resources for the source patient
- If none exist, load a local `procedure_task4.json` template
- Transform the Procedure for the **cloned target patient**:
  - Update `subject.reference`
  - Set `performedDateTime` to the current timestamp
- POST the Procedure to the Primary Care FHIR server
- Save the new Procedure ID to `src/data/procedure_id.txt` and read it back to verify the resource exists

### Task 5 – HL7 v2.5 ADT^A01 Message Generation
- Fetch **Patient**, **Condition**, and **Encounter** resources from **OpenEMR** for the same source patient
- Prioritize SNOMED **840539006** (COVID-19) if present among Conditions
- Use Hermes to:
  - Resolve the SNOMED preferred term
  - Automatically map the SNOMED code to an **ICD-10** code
- Build an HL7 v2.5 **ADT^A01** message using `hl7apy` with segments:
  - `MSH` – Message header
  - `EVN` – Event information
  - `PID` – Patient demographics
  - `PV1` – Visit and location details
  - `DG1` – Diagnosis with both ICD-10 and SNOMED identifiers
- Export the HL7 message in ER7 format to:
  - `src/data/task5_adt_message.txt`
    
---

## Project Structure

```
FA25_B581_Final_Project_OpenEMR_Group_2/
├── assets/
│   └── images/                     # Project screenshots & visual assets
│       ├── BPMN.png
│       ├── etlimg.png
│       ├── etlpipeline.png
│       ├── insights1.png
│       ├── insights2.png
│       ├── aravind.jpeg
│       ├── bhavitha.jpeg
│       ├── lakshitha.jpeg
│       └── sakshi.jpeg
│
├── src/
│   ├── task1.py                    # Task 1 – Extract & Load Patient + Condition
│   ├── validation_1.py             # Validation script for Task 1
│   ├── task2.py                    # Task 2 – Child Condition ETL
│   ├── validation_2.py             # Validation script for Task 2
│   ├── task3.py                    # Task 3 – Observation ETL
│   ├── task4.py                    # Task 4 – Procedure ETL
│   ├── task5.py                    # Task 5 – HL7 ADT Message Generator
│   ├── registration.py             # FHIR token registration
│   ├── refresh_token.py            # Utility for refreshing expired tokens
│   ├── get_fhir_resource.py        # GET request handler for FHIR APIs
│   ├── __init__.py
│   │
│   └── data/                       # Input & Output JSON/Text Data Files
│       ├── client_id.txt           # OAuth credentials
│       ├── client_secret.txt
│       ├── access_token.json       # Generated token (gitignored)
│       ├── patient.json            # Task 1 output
│       ├── condition.json          # Task 1 output
│       ├── task2_child.json        # Task 2 output
│       ├── observation_task3.json  # Task 3 output
│       ├── observation_id.txt
│       ├── procedure_task4.json    # Task 4 output
│       ├── procedure_id.txt        # Task 4 generated ID
│       └── task5_adt_message.txt   # HL7 Message result for Task 5
│       
│
├── README.md                       # Project Documentation
├── about.md                        # Project overview
├── etl_pipeline.md                 # ETL workflow details
├── insights.md                     # Observations & insights
├── team_contributions.md           # Team member work split
├── index.md                        # GitHub Pages website routing
├── _config.yml                     # Jekyll configuration for website
├── requirements.txt                # Python dependencies
└── .gitignore


```

---

## Prerequisites

**Python 3.12+**

**Access to:**
- OpenEMR FHIR server
- Primary Care EHR FHIR server
- Hermes terminology server

**A valid access token JSON file for OpenEMR:**
- Must be placed at: `src/data/access_token.json`
- Structure example:
```json
{
  "access_token": "YOUR_OAUTH_ACCESS_TOKEN_HERE"
}
```

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
# or
.venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add the access token

- Create the `src/data` directory if it does not exist
- Add your `access_token.json` file there (this file is not committed to GitHub)

---

## Running the ETL Scripts

💡 **Order matters:** later tasks depend on artifacts produced by earlier ones.

From the project root (or `src`), with your virtual environment activated:

### 1. Task 1 – Parent Condition ETL

```bash
python src/task1.py
```

This will:
- Find the source patient in OpenEMR
- Clone the patient and parent Condition to the target server
- Save:
  - `src/data/patient.json`
  - `src/data/condition.json`

Then run validation:

```bash
python src/validation_1.py
```

### 2. Task 2 – Child Condition ETL

```bash
python src/task2.py
```

This will:
- Reuse the cloned patient (ID loaded from `patient.json`)
- Create a child-term Condition on the target server
- Save `src/data/task2_child.json`

Then run validation:

```bash
python src/validation_2.py
```

### 3. Task 3 – Observation ETL (Blood Pressure)

```bash
python src/task3.py
```

This will:
- Check OpenEMR for an existing BP panel Observation (LOINC 85354-9)
- If not found, use `src/data/observation_task3.json`
- Transform it for the cloned patient and POST to the target server
- Save the new Observation ID to `src/data/observation_id.txt` and verify it via a GET

### 4. Task 4 – Procedure ETL

```bash
python src/task4.py
```

This will:
- Check OpenEMR for Procedures for the source patient
- If none exist, use `src/data/procedure_task4.json`
- Transform it for the cloned patient and POST to the target server
- Save the new Procedure ID to `src/data/procedure_id.txt` and verify it via a GET

### 5. Task 5 – HL7 ADT^A01 Message Generation

```bash
python src/task5.py
```

This will:
- Fetch Patient, Condition, and Encounter resources from OpenEMR
- Resolve SNOMED 840539006 and map it to ICD-10 via Hermes
- Generate an HL7 v2.5 ADT^A01 message using `hl7apy`
- Save the message to: `src/data/task5_adt_message.txt`
- Print the HL7 message to the console for review

---

## Project Website

The project website explains:
- The ETL design and data flow for each task
- How FHIR, SNOMED CT, ICD-10, and HL7 v2 are used together
- Screenshots and code snippets demonstrating each step and validation

**Project Website:**  
`https://pages.github.iu.edu/asambha/FA25_B581_Final_Project_OpenEMR_Group_2/`

---

## Additional Notes & Dependencies

### Key Python packages (see `requirements.txt` for full list):
- **requests** – HTTP client for FHIR and Hermes APIs
- **hl7apy** – Building and serializing the HL7 v2 ADT^A01 message
- **Standard library modules:** json, datetime, pathlib, pprint, etc.

### Sensitive files:
- *`access_token.json`, `client_id.txt`, `client_secret.txt` are added locally only and excluded via `.gitignore` for security. 

---

## GitHub Repository

This repository contains:
- All Python ETL and validation scripts (Tasks 1–5)
- The data directory with JSON templates and generated artifacts (except secrets)
- The project website files
- `.gitignore` and `requirements.txt`
- This `README.md`

**Repository URL :**  
`https://github.iu.edu/asambha/FA25_B581_Final_Project_OpenEMR_Group_2`

