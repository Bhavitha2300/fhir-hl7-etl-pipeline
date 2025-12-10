---
layout: default
title: About / Presentation
---

<div class="immersive-header-container">
  <div class="header-content-wrapper">
    
    <h1 class="glow-text">About / Presentation</h1>

    <nav class="dark-nav">
      <strong>Navigation:</strong> 
      <a href="index.html">Home</a> | 
      <a href="etl_pipeline.html">ETL Pipeline</a> | 
      <a href="insights.html">Insights</a> | 
      <a href="team_contributions.html">Team Contributions</a> | 
      <a href="about.html" class="active" style="color: #ffffff !important; text-shadow: 0 0 10px #4db8ff; text-decoration: none;">About / Presentation</a>
    </nav>

    <div class="hero-image-wrapper">
      <img src="assets/images/etlimg.png" 
           alt="ETL Project Visualization" 
           class="blended-hero-image">
    </div>
      
  </div>
</div>

# About / Presentation

Healthcare systems often struggle to exchange data due to incompatible formats, standards, and protocols. Our project solves this by creating an end-to-end data flow.

---

## Project Goal

Our goal was to extract patient data from **OpenEMR (FHIR)**, transform it, load it into a **Primary Care FHIR server**, and generate an **HL7 v2 message** for interoperability with legacy systems.

<div style="display: flex; gap: 20px; justify-content: space-around; margin-top: 1.5rem;">
    <div class="section-box" style="flex: 1;">
        <h4>Why FHIR?</h4>
        <ul>
            <li>Modern standard used for health data exchange</li>
            <li>JSON/XML structure allows easy processing</li>
            <li>Works through REST APIs for automated access</li>
        </ul>
    </div>
    <div class="section-box" style="flex: 1;">
        <h4>Why HL7 v2?</h4>
        <ul>
            <li>Still widely used in hospitals and legacy systems</li>
            <li>Enables older systems to consume patient information</li>
            <li>Proves real interoperability when paired with FHIR</li>
        </ul>
    </div>
</div>

---

## ETL Pipeline Overview (Visualized Flow)

<div class="pipeline-flow-container">
    <div class="flow-box">OpenEMR (FHIR Source)</div>
    <div class="flow-arrow">▼</div>
    <div class="flow-label">Extract (FHIR API + Token Auth)</div>
    <div class="flow-arrow">▼</div>
    <div class="flow-box">Python ETL Script</div>
    <div class="flow-arrow">▼</div>
    <div class="flow-label">Transform (Hermes SNOMED CT + Mapping)</div>
    <div class="flow-arrow">▼</div>
    <div class="flow-box">Primary Care FHIR Target</div>
    <div class="flow-arrow">▼</div>
    <div class="flow-label">Load + Validate</div>
    <div class="flow-arrow">▼</div>
    <div class="flow-box">HL7 v2</div>
</div>

We built a reusable ETL workflow that:

- Extracts Patient + Condition  
- Transforms SNOMED with Hermes  
- Loads Patient, Condition, Observation, Procedure  
- Validates with `$validate`  
- Generates HL7 ADT message with ICD-10 mapping  

---

## ETL Pipeline Demonstration Summary

We will now walk through each task separately, demonstrating the required five coding tasks.

<div class="task-horizontal-container">
    
    <div class="task-horizontal-card">
        <h3>Task 1 – Parent ETL: Patient + Gingivitis Condition</h3>
        
        <div class="task-section">
            <h4>Extract:</h4>
            <ul>
                <li>We searched patients using FHIR search parameters: family=Kuvalis&gender=male</li>
                <li>Retrieved conditions - identified SNOMED 66383009 Gingivitis</li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Transform:</h4>
            <ul>
                <li>Looked up parent SNOMED concept using Hermes - 18718003 Gingival disease</li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Load:</h4>
            <ul>
                <li>Created a new cloned Patient with transformed address + identifier</li>
                <li>Posted Condition to Target FHIR server</li>
                <li>Saved patient.json & condition.json locally</li>
            </ul>
        </div>
        
        <div class="task-output">
            <strong>Output:</strong> Patient + Condition successfully cloned & stored
        </div>
    </div>

    <div class="task-horizontal-card">
        <h3>Task 2 – Child ETL: Create Child Condition</h3>
        
        <div class="task-section">
            <h4>Extract:</h4>
            <ul>
                <li>Used gingivitis concept again for the same patient</li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Transform:</h4>
            <ul>
                <li>Used child concept - 31642005 Acute Gingivitis</li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Load:</h4>
            <ul>
                <li>Posted child Condition to Target FHIR server</li>
                <li>Validated using <code>$validate</code> endpoint</li>
                <li>Saved child_condition.json locally</li>
            </ul>
        </div>
        
        <div class="task-output">
            <strong>Output:</strong> Child Condition successfully validated and stored
        </div>
    </div>

    <div style="text-align: center; margin: 2rem 0;">
        <img src="assets/images/insights1.png" alt="Task 2 Visualization" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
    </div>

    <div class="task-horizontal-card">
        <h3>Task 3 – Observation ETL (Blood Pressure)</h3>
        
        <div class="task-section">
            <h4>Extract:</h4>
            <ul>
                <li>Checked if Observation  exists, fallback to template if needed</li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Transform:</h4>
            <ul>
                <li>Inserted Patient ID, updated timestamp automatically</li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Load:</h4>
            <ul>
                <li>Observation created successfully</li>
                <li>Verification GET performed</li>
            </ul>
        </div>
        
        <div class="task-output">
            <strong>Output:</strong> Blood Pressure Observation successfully posted
        </div>
    </div>

    <div class="task-horizontal-card">
        <h3>Task 4 – Procedure ETL</h3>
        
        <div class="task-section">
            <h4>Extract:</h4>
            <ul>
                <li>Checked Procedures for patient</li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Transform:</h4>
            <ul>
                <li>Used template if none found; inserted patient link + <code>performedDateTime</code></li>
            </ul>
        </div>
        
        <div class="task-section">
            <h4>Load:</h4>
            <ul>
                <li>Procedure posted - Saved new ID - Verified via GET request</li>
            </ul>
        </div>
        
        <div class="task-output">
            <strong>Output:</strong> Procedure resource successfully created and verified
        </div>
    </div>

    <div class="task-horizontal-card">
        <h3>Task 5 – HL7 Interoperability Conversion</h3>
        
        <div class="task-section">
            <h4>Data used:</h4>
            <p>FHIR JSON - HL7 v2.5 ADT A01 format</p>
        </div>
        
        <div class="task-section">
            <h4>Steps:</h4>
            <ul>
                <li>Map SNOMED 840539006 COVID-19 - ICD-10 using Hermes</li>
                <li>Generate MSH | PID | PV1 | DG1 segments</li>
                <li>ADT A01 file exported as <code>.txt</code></li>
            </ul>
        </div>
        
        <div class="task-output">
            <strong>Output:</strong> HL7 v2.5 ADT message successfully generated with ICD-10 mapping
        </div>
    </div>

    <div style="text-align: center; margin: 2rem 0;">
        <img src="assets/images/insights2.png" alt="Task 5 Visualization" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
    </div>

</div>

---

## Key Insights from Source API 

- Multiple conditions existed for the same patient - supports real clinical complexity.
- SNOMED 66383009 (Gingivitis) successfully linked to parent Gingival disease and child Acute Gingivitis.
- The source FHIR server stored data using SNOMED CT coding for conditions.
  
--- 

## Challenges We Faced 
- Multiple expired tokens interrupted API calls - required consistent regeneration workflow.
- Hermes responses were complex - needed careful parsing of concept hierarchy.
- ICD-10 mapping was not available directly for Gingivitis, only a narrow child concept (Acute Gingivitis) returned.
  To demonstrate HL7 interoperability with exact ICD-10 mapping, we switched to COVID-19 for Task 5.

--- 

## Key lessons and best practices 

- Starting from Patient ETL made later tasks easier to extend and maintain.
- SNOMED - ICD-10 mapping improved interoperability and clinical relevance.
- Validating resources using $validate ensured clean, error-free loading.
- JSON templates made Observation and Procedure creation faster and more consistent.

---

## Real-World Application

If deployed in healthcare organizations, this pipeline would: 

- Enable smooth EHR data migration.
- Automate clinical resource creation.
- Improve interoperability between FHIR & HL7 systems.
- Support billing via ICD-10 mapping.
- Reduce manual data entry & errors.
  
---

## About The Team & Contributors

We are pursuing a **Master of Science in Health Informatics at Indiana University Indianapolis**, leveraging our clinical education to build strong informatics and interoperability skills.

<div style="display: flex; flex-wrap: wrap; gap: 20px; margin-top: 1.5rem;">
    
    <div class="team-member" style="flex: 1 1 45%;">
        <img src="assets/images/lakshitha.jpeg" alt="FNU Lakshitha Profile" class="profile-picture">
        <p class="member-title">FNU Lakshitha</p>
        <p class="sub-detail">Delhi, India | Bachelor's in Pharmacy</p>
        <p>Studying Health Informatics, focusing on standardized terminologies, API data integration, and digital workflows.</p>
    </div>
    
    <div class="team-member" style="flex: 1 1 45%;">
        <img src="assets/images/sakshi.jpeg" alt="Sakshi Mehta Profile" class="profile-picture">
        <p class="member-title">Sakshi Mehta</p>
        <p class="sub-detail">Gujarat, India | Bachelor's in Dental Surgery</p>
        <p>Applying knowledge of clinical documentation and interoperability standards in Health Informatics studies.</p>
    </div>
    
    <div class="team-member" style="flex: 1 1 45%;">
        <img src="assets/images/bhavitha.jpeg" alt="Bhavitha Asam Profile" class="profile-picture">
        <p class="member-title">Bhavitha Asam</p>
        <p class="sub-detail">Telangana, India | Bachelor's in Dental Surgery</p>
        <p>Focusing on EHR usability, digital care documentation, and practice workflows within the Health Informatics program.</p>
    </div>
    
    <div class="team-member" style="flex: 1 1 45%;">
        <img src="assets/images/aravind.jpeg" alt="Aravind Kuruvikkattil Venugopalan Profile" class="profile-picture">
        <p class="member-title">Aravind K V</p>
        <p class="sub-detail">Kerala, India | Bachelor's in Ayurvedic Medicine</p>
        <p>Specializing in structured terminology, data mapping, and ETL automation for healthcare data exchange.</p>
    </div>

</div>

---

<h2 style="text-align: center; color: #0366d6;">Thank you for visiting our ETL interoperability project!</h2>
<p style="text-align: center; font-style: italic;">Please see the <a href="team_contributions.html" style="color: #0366d6;">Team Contributions</a> page for individual roles and reflections.</p>

<p style="text-align: center; margin-top: 2rem;">
  <a href="index.html">[ View Project Home]</a> |
  <a href="insights.html">[View Project Insights ]</a>
</p>

<style>
/* --- IMMERSIVE HEADER STYLES --- */

.immersive-header-container {
  background: linear-gradient(135deg, #021129 0%, #072c5e 100%);
  color: #ffffff;
  margin-left: -1rem; 
  margin-right: -1rem;
  padding: 3rem 1.5rem 1rem 1.5rem;
  border-radius: 0 0 20px 20px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.4);
  margin-bottom: 3rem;
}

@media (min-width: 800px) {
  .immersive-header-container {
      margin-left: -3rem; 
      margin-right: -3rem;
  }
}

.header-content-wrapper {
  max-width: 900px;
  margin: 0 auto;
  text-align: center;
}

.glow-text {
  color: #fff;
  text-shadow: 0 0 20px rgba(0, 122, 204, 0.9);
  margin-bottom: 1.5rem;
  font-weight: 700;
}

.dark-nav {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.15);
  padding: 0.8rem 1.2rem;
  border-radius: 50px;
  color: #ccc;
  display: inline-block;
  backdrop-filter: blur(5px);
}

.dark-nav strong {
    color: #fff;
    margin-right: 5px;
}

.dark-nav a {
  color: #4db8ff !important;
  text-decoration: none;
  padding: 0 5px;
  transition: color 0.3s ease;
}

.dark-nav a:hover {
  color: #ffffff !important;
  text-shadow: 0 0 10px #4db8ff;
  text-decoration: none;
}

.hero-image-wrapper {
  position: relative;
  margin-top: 2.5rem;
  border-radius: 12px;
  box-shadow: 0 0 50px rgba(0, 122, 204, 0.25); 
  transition: transform 0.3s ease;
}

.hero-image-wrapper:hover {
    transform: scale(1.01);
}

.blended-hero-image {
  max-width: 100%;
  height: auto;
  display: block;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

/* --- SECTION BOX STYLES --- */
.section-box {
    border-left: 5px solid #0366d6;
    background: #f9f9f9;
    padding: 1rem 1.5rem;
    margin: 1.5rem 0;
    border-radius: 4px;
}

.section-box h4 {
    color: #0366d6;
    margin-top: 0;
}

/* --- PIPELINE FLOW STYLES --- */
.pipeline-flow-container {
    background: #f8f9fa;
    border: 2px solid #e1e4e8;
    border-radius: 12px;
    padding: 2.5rem;
    margin: 2rem auto;
    max-width: 600px;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.flow-box {
    background: #ffffff;
    border: 2px solid #0366d6;
    border-radius: 8px;
    padding: 1rem 1.5rem;
    margin: 0.5rem auto;
    font-weight: 600;
    color: #0366d6;
    box-shadow: 0 2px 8px rgba(3, 102, 214, 0.15);
}

.flow-arrow {
    color: #0366d6;
    font-size: 1.5rem;
    margin: 0.3rem 0;
    font-weight: bold;
}

.flow-label {
    color: #586069;
    font-size: 0.9rem;
    font-style: italic;
    margin: 0.3rem 0;
}

/* --- HORIZONTAL TASK CARDS --- */
.task-horizontal-container {
    display: flex;
    flex-direction: column;
    gap: 2rem;
    margin: 2rem 0;
}

.task-horizontal-card {
    background: #ffffff;
    border-left: 5px solid #007acc;
    border-radius: 8px;
    padding: 1.5rem;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.task-horizontal-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 6px 20px rgba(0,0,0,0.15);
}

.task-horizontal-card h3 {
    color: #007acc;
    margin-top: 0;
    margin-bottom: 1rem;
    font-size: 1.3rem;
    border-bottom: 2px solid #e1e4e8;
    padding-bottom: 0.5rem;
}

.task-section {
    margin-bottom: 1rem;
}

.task-section h4 {
    color: #24292e;
    font-size: 1rem;
    margin-bottom: 0.5rem;
    font-weight: 600;
}

.task-section ul {
    margin: 0.3rem 0;
    padding-left: 1.5rem;
}

.task-section li {
    margin-bottom: 0.3rem;
    color: #586069;
    line-height: 1.5;
}

.task-output {
    background: #f0f7ff;
    border-left: 3px solid #28a745;
    padding: 0.8rem 1rem;
    margin-top: 1rem;
    border-radius: 4px;
    color: #24292e;
}

/* --- TEAM MEMBER STYLES --- */
.team-member {
    border: 1px solid #ddd;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    background: #fff;
    box-shadow: 0 8px 15px rgba(0, 0, 0, 0.15);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    border-top: 5px solid #007acc;
}

.team-member:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 25px rgba(0, 0, 0, 0.2);
}

.profile-picture {
    width: 100px;
    height: 100px;
    border-radius: 50%;
    object-fit: cover;
    margin-bottom: 1rem;
    border: 3px solid #007acc;
}

.member-title {
    font-size: 1.2em;
    font-weight: bold;
    color: #333;
    margin-top: 0;
}

.sub-detail {
    font-style: italic;
    color: #666;
    margin-top: 0.2rem;
}
</style>
