---
layout: default
title: Team Contributions
---

<div class="immersive-header-container">
  <div class="header-content-wrapper">
    
    <h1 class="glow-text">Team Contributions</h1>

    <nav class="dark-nav">
      <strong>Navigation:</strong> 
      <a href="index.html">Home</a> | 
      <a href="etl_pipeline.html">ETL Pipeline</a> | 
      <a href="insights.html">Insights</a> | 
      <a href="team_contributions.html" class="active" style="color: #ffffff !important; text-shadow: 0 0 10px #4db8ff; text-decoration: none;">Team Contributions</a> | 
      <a href="about.html">About / Presentation</a>
    </nav>

    <div class="hero-image-wrapper">
      <img src="assets/images/etlimg.png" 
           alt="ETL Project Visualization" 
           class="blended-hero-image">
    </div>
      
  </div>
</div>

## Team Roles & Responsibilities

Our team collaborated on the design, implementation, validation, and documentation of an ETL pipeline integrating **OpenEMR FHIR**, **Hermes SNOMED CT**, a **Primary Care EHR FHIR server**, and **HL7 v2 message generation**.

Each member took primary ownership of specific coding tasks (1–5), while also reviewing and testing one another's work to ensure consistency and quality.

---

<div class="team-grid">

<div class="team-card">
<div class="member-header">
  <img src="assets/images/sakshi.jpeg" alt="Sakshi Mehta" class="profile-pic">
  <div>
    <h2>Sakshi Mehta</h2>
    <p class="role">ETL Setup & Task 1 Lead</p>
  </div>
</div>

<h3>Main Responsibilities</h3>
<ul>
  <li>Set up the project structure, virtual environment, and Git repository</li>
  <li>Implemented <strong>Coding Task 1</strong> (patient & parent condition ETL) and common helper functions for FHIR & API calls</li>
  <li>Helped write the <strong>Home & Project Overview</strong> section of the website and described the overall ETL pipeline</li>
</ul>

<h3>Reflection</h3>
<blockquote>
"I learned how to set up a real ETL project from scratch and connect to a FHIR server. Working on the overview page helped me see the big picture of how all the tasks fit together."
</blockquote>
</div>

<div class="team-card">
<div class="member-header">
  <img src="assets/images/lakshitha.jpeg" alt="FNU Lakshitha" class="profile-pic">
  <div>
    <h2>Lakshita</h2>
    <p class="role">Terminology & Validation Lead</p>
  </div>
</div>

<h3>Main Responsibilities</h3>
<ul>
  <li>Implemented <strong>Coding Task 2</strong> (child condition ETL) using SNOMED parent/child concepts and Hermes</li>
  <li>Wrote and refined validation scripts for Task 1 and Task 2 using custom FHIR profiles and <code>$validate</code></li>
  <li>Helped write the <strong>ETL Pipeline Documentation</strong> page, especially the Extraction & Transformation sections and Task 1-2 descriptions</li>
</ul>

<h3>Reflection</h3>
<blockquote>
"This project taught me how clinical codes like SNOMED and ICD-10 are used in practice. I also saw how important validation and clear documentation are for making the pipeline understandable."
</blockquote>
</div>

<div class="team-card">
<div class="member-header">
  <img src="assets/images/bhavitha.jpeg" alt="Bhavitha Asam" class="profile-pic">
  <div>
    <h2>Bhavitha Asam</h2>
    <p class="role">Observation & Procedure ETL Developer</p>
  </div>
</div>

<h3>Main Responsibilities</h3>
<ul>
  <li>Implemented <strong>Coding Task 3</strong> (blood pressure Observation ETL) and <strong>Task 4</strong> (Procedure ETL)</li>
  <li>Added extract-transform-load logic, file saving, and basic verification (reading back created resources)</li>
  <li>Contributed to the <strong>ETL Pipeline Documentation</strong> page for Tasks 3-4 and helped create content for <strong>Insights page</strong> and visualizations</li>
</ul>

<h3>Reflection</h3>
<blockquote>
"Working on Observations and Procedures helped me get comfortable with FHIR resource structures and ETL patterns. I liked turning raw JSON responses into something we could explain and visualize on the website."
</blockquote>
</div>

<div class="team-card">
<div class="member-header">
  <img src="assets/images/aravind.jpeg" alt="Aravind Kuruvikkattil Venugopalan" class="profile-pic">
  <div>
    <h2>Aravind K V</h2>
    <p class="role">HL7 & Website / Presentation Lead</p>
  </div>
</div>

<h3>Main Responsibilities</h3>
<ul>
  <li>Implemented <strong>Coding Task 5</strong> (HL7 ADT message generation from FHIR data) using <code>hl7apy</code> and Hermes mappings</li>
  <li>Organized screenshots, outputs, and wrote most of the <strong>About & Presentation</strong> page content</li>
  <li>Created the <strong>Team Contributions</strong> page and helped polish the <strong>Home page</strong> for readability and flow</li>
</ul>

<h3>Reflection</h3>
<blockquote>
"I enjoyed translating FHIR data into HL7 v2 and then explaining it in simple language on the website. Helping with the final presentation content and layout made the project feel complete and professional."
</blockquote>
</div>

</div>

---

## Contributions Summary Table

<table class="summary-table">
  <thead>
    <tr>
      <th>Team Member</th>
      <th>Role</th>
      <th>Primary Tasks</th>
      <th>Key Deliverables</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Sakshi Mehta</td>
      <td>ETL Setup & Task 1 Lead</td>
      <td>Task 1, Project Setup</td>
      <td>Patient creation, Parent Condition, Project structure, Home page</td>
    </tr>
    <tr>
      <td>FNU Lakshitha</td>
      <td>Terminology & Validation Lead</td>
      <td>Task 2, Validation</td>
      <td>Child Condition, Validation scripts, ETL Documentation</td>
    </tr>
    <tr>
      <td>Bhavitha Asam</td>
      <td>Observation & Procedure ETL Developer</td>
      <td>Task 3, Task 4</td>
      <td>Blood Pressure Observation, Procedure, Insights page</td>
    </tr>
    <tr>
      <td>Aravind Kuruvikkattil Venugopalan</td>
      <td>HL7 & Website / Presentation Lead</td>
      <td>Task 5, Website</td>
      <td>HL7 ADT message, Presentation content, Team Contributions page</td>
    </tr>
  </tbody>
</table>

---

## Summary of Teamwork

<div class="summary-box">

- Shared Ownership of Tasks 1–5 – Each member led one or more coding tasks but all scripts were reviewed by the group.<br>
- Consistent ETL Design – The same patient and Condition data were reused across tasks to build a unified interoperability story.<br>
- Collaborative Debugging – We worked together on token issues, Hermes edge cases, validation errors, and JSON structure fixes.<br>
- Aligned with Grading Criteria – Our code, website, diagrams, and documentation were planned together to meet the project rubric.

</div>

---

## Collective Lessons Learned

**Technical Skills:**
* FHIR resource structure and API interactions
* SNOMED CT terminology hierarchies and parent/child relationships
* OAuth2 authentication and secure token management
* Python ETL pipeline development with error handling
* HL7 v2 message construction and segment mapping
* Resource validation against FHIR profiles

**Collaboration Skills:**
* Clear communication is essential for distributed work
* Regular check-ins prevent integration issues
* Documentation should be written alongside code
* Code reviews improve overall quality and catch errors early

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

/* --- TEAM CARD STYLES --- */

.team-grid {
    display: flex;
    flex-direction: column;
    gap: 2.5rem;
    margin: 2rem 0;
}

.team-card {
    background: #ffffff;
    border-radius: 15px;
    padding: 2rem;
    box-shadow: 0 10px 20px rgba(0,0,0,0.18), 0 6px 6px rgba(0,0,0,0.1); 
    border-top: 5px solid #007acc;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.team-card:hover {
    transform: translateY(-7px);
    box-shadow: 0 15px 30px rgba(0,0,0,0.25), 0 8px 8px rgba(0,0,0,0.15);
}

.member-header {
    display: flex;
    align-items: center;
    gap: 1.5rem;
    margin-bottom: 1.5rem;
    padding-bottom: 1rem;
    border-bottom: 2px solid #f0f0f0;
}

.profile-pic {
    width: 100px;
    height: 100px;
    border-radius: 50%;
    object-fit: cover;
    border: 4px solid #007acc;
    box-shadow: 0 4px 10px rgba(0,0,0,0.15);
}

.member-header h2 {
    margin: 0;
    color: #007acc;
    font-size: 1.5rem;
}

.role {
    color: #555;
    font-weight: bold;
    font-size: 1rem;
    margin: 0.5rem 0 0 0;
}

.team-card blockquote {
    background: #f9f9f9;
    border-left: 4px solid #007acc;
    padding: 1rem;
    margin: 1rem 0 0 0;
    font-style: italic;
    color: #555;
    border-radius: 0 8px 8px 0;
}

.summary-box {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 2rem;
    border-radius: 12px;
    font-size: 1.1rem;
    line-height: 1.8;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}

.summary-table {
    width: 100%;
    border-collapse: collapse;
    margin: 2rem 0;
    box-shadow: 0 4px 10px rgba(0,0,0,0.1);
    border-radius: 8px;
    overflow: hidden;
}

.summary-table th, .summary-table td {
    padding: 12px 15px;
    text-align: left;
    border-bottom: 1px solid #ddd;
}

.summary-table th {
    background-color: #007acc;
    color: white;
    font-weight: bold;
    text-transform: uppercase;
    font-size: 0.9em;
}

.summary-table tr:nth-child(even) {
    background-color: #f9f9f9;
}

.summary-table tr:hover {
    background-color: #f0f8ff;
}
</style>
