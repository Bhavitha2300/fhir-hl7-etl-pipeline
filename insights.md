---
layout: default
title: Insights
---

<div class="immersive-header-container">
  <div class="header-content-wrapper">
    
    <h1 class="glow-text">Project Insights</h1>

    <nav class="dark-nav">
      <strong>Navigation:</strong> 
      <a href="index.html">Home</a> | 
      <a href="etl_pipeline.html">ETL Pipeline</a> | 
      <a href="insights.html" class="active" style="color: #ffffff !important; text-shadow: 0 0 10px #4db8ff; text-decoration: none;">Insights</a> | 
      <a href="team_contributions.html">Team Contributions</a> | 
      <a href="about.html">About / Presentation</a>
    </nav>

    <div class="hero-image-wrapper">
      <img src="assets/images/etlimg.png" 
           alt="ETL Project Visualization" 
           class="blended-hero-image">
    </div>
      
  </div>
</div>

# What We Learned from the Project

Our project journey with OpenEMR and FHIR was as much about collaboration and problem-solving as it was about technology. Along the way, we deepened our understanding of healthcare data standards, refined our engineering practices, and learned how to work effectively as a team on a complex integration pipeline.

---

## Technical Insights

### 1. Authentication & Tokens
- We discovered that the OpenEMR access token expires every one hour, requiring re-generation during development.
- This taught us practical API session handling and token refresh workflows.
- Helped us understand real-world authentication challenges in healthcare systems.

### 2. Working with FHIR Resources
- Worked with Patient, Condition, Observation, and Procedure resources across two FHIR servers.
- Response behavior differed between servers, so checking HTTP status codes was necessary.
- After Task 1, the ETL flow became easier to replicate and scale for later tasks.

### 3. SNOMED Terminology & Parent/Child Concepts
- Fetching preferred terms and extended concept info using Hermes was initially challenging.
- Navigating parent & child relationships increased our understanding of SNOMED hierarchies.
- Implementing ICD-10 mapping required parsing terminology responses and selecting appropriate codes.

![SNOMED Terminology Insights](assets/images/insights1.png)

### 4. HL7 Message Building
- Constructing an HL7 ADT message using hl7apy was a completely new skill.
- Mapping FHIR data to HL7 segments like PID, PV1, DG1 required correct formatting and structure.
- Exporting messages into `.txt` helped us visualize how real hospitals exchange data.

![HL7 Message Building](assets/images/insights2.png)

### 5. GitHub & Deployment Learning
- Learned to manage a repository, commit progressively, and maintain file structure.
- Hosted our project website using GitHub Pages.
- Ensured that sensitive files like access tokens were excluded from version control.

---

## Project & Team Insights

Beyond the technical work, the success of our project depended on how we organized and collaborated as a team.

- **Task-based division**: Dividing the workflow into Tasks 1-5 made it easier to assign ownership, maintain accountability, and work efficiently in parallel.

- **Consistent repository structure**: Using a uniform folder layout (`src/`, `data/`, `assets/`) kept our codebase clean and intuitive for everyone.

- **Document-first mindset**: Writing comprehensive documentation for each step forced us to articulate our process clearly, which helped us identify knowledge gaps early.

- **Incremental commits**: Making small, frequent commits proved far more effective than large, end-of-day pushes when debugging complex ETL logic.

- **Lightweight communication**: We used GitHub Issues and Discussions as an informal but effective way to track progress, troubleshoot problems, and stay aligned across tasks.

---

## Challenges and How We Resolved Them

| **Challenge** | **Description of Issue** | **How We Resolved It** |
|--------------|--------------------------|------------------------|
| OAuth Access Token Authentication | Difficulty maintaining valid access tokens for API access; tokens expired frequently and caused failed requests | Consulted professor for clarification, held group troubleshooting sessions, tested token flow across different machines, and documented a consistent method to regenerate tokens |
| SNOMED CT Hierarchy Mapping | Understanding parent-child relationships and interpreting Hermes API response structure was challenging | Experimented with `/extended` endpoint, explored `parentRelationships`, `preferredDescription`, and `fsn` fields until mappings became consistent |
| ICD-10 Mapping Limitations | Initial condition (Gingivitis – 66383009) did not return adequate ICD-10 mapping results | Switched to COVID-19 condition for HL7 interoperability demonstration, enabling automated SNOMED - ICD-10 mapping within workflow |
| GitHub Pages Deployment Issues | Pages failed to render correctly due to folder structure and broken link references | Standardized directory structure, used consistent relative paths, and tested builds locally before final deployment |

---

## ETL Pipeline Architecture

The diagram below illustrates our complete end-to-end ETL workflow, showing how data flows from the OpenEMR source system through our Python transformation pipeline, with terminology enrichment from Hermes, and ultimately into both modern FHIR-based and legacy HL7 v2 target systems.

![ETL Pipeline Architecture](assets/etl_diagram.png)

**Key workflow components:**

1. **Extract**: Patient, Condition, Observation, and Procedure resources are retrieved from the OpenEMR FHIR server using authenticated API calls
2. **Transform**: Clinical data is enriched using SNOMED CT parent/child concept lookups from the Hermes terminology server, and restructured to match target system requirements
3. **Load to Target**: Transformed resources are validated and posted to the Primary Care FHIR server with proper patient references and profile conformance
4. **Generate HL7 v2**: FHIR resources are converted into ADT^A01 messages for legacy system interoperability, including ICD-10 code mapping

This architecture demonstrates how modern healthcare systems can bridge the gap between contemporary FHIR-based platforms and traditional HL7 v2 messaging infrastructure.

---

## Potential Improvements

### Automate End-to-End Execution
- Combine all ETL steps into a single pipeline workflow for seamless execution.

### Enhanced Error Handling
- Add retry logic, better exception handling, and logging for expired tokens or failed requests.

### UI Dashboard for Monitoring
- Build a web dashboard to visualize created resources and validation results live.

### Expand Resource Coverage
- Include more FHIR entities like Medications, Allergies, Immunizations, Labs, Imaging Reports.

### Advanced Terminology Mapping
- Extend terminology work using LOINC, RxNorm and support bulk SNOMED lookups.

### Improve HL7 Message Generation
- Add more HL7 segments (OBX, AL1, IN1) and support additional message types (A03, ORU).

---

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
</style>
