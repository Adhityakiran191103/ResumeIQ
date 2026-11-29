
# ResumeIQ — AI-Powered ATS Resume Optimizer

ResumeIQ is a Python-based resume analysis and optimization application that evaluates how well a candidate's resume matches a target job description.

It extracts structured information from resumes, performs job-specific compatibility scoring, generates actionable recommendations, and creates improved resumes in DOCX and PDF formats.

## Key Features

- **Resume Parsing:** Extract information from PDF and DOCX resumes.
- **Candidate Profile Extraction:** Identify contact information, skills, experience, education, projects and certifications.
- **Job Description Analysis:** Extract job requirements and relevant skills.
- **ATS Compatibility Scoring:** Calculate resume-to-job matching scores.
- **Skill Matching:** Identify matched and missing job requirements.
- **Recommendations:** Generate actionable resume improvement suggestions.
- **Resume Optimization:** Generate evidence-based improvements without inventing candidate qualifications.
- **Document Export:** Download generated resumes in DOCX and PDF formats.
- **Interactive Dashboard:** Explore the application through a Streamlit interface.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Document Processing | PDF and DOCX extraction |
| AI / NLP | Resume analysis and semantic matching components |
| Testing | Pytest |
| Security | pip-audit |
| Version Control | Git and GitHub |

## Project Architecture

```text
ResumeIQ/
│
├── ai_engine/
│   ├── scoring/
│   └── improvement/
│
├── document_processing/
│
├── job_analysis/
│
├── resume_analysis/
│
├── evaluation/
│
├── frontend/
│   ├── app.py
│   ├── components/
│   ├── services/
│   └── styles/
│
├── tests/
│
├── requirements.txt
├── ai-requirements.txt
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ResumeIQ
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

Install additional AI dependencies if required by your setup:

```bash
python -m pip install -r ai-requirements.txt
```

### 5. Run the application

```bash
python -m streamlit run frontend/app.py
```

Open:

http://localhost:8501

## Testing

Run the complete automated test suite:

```bash
python -m pytest -q
```

## Security Audit

Check installed Python dependencies:

```bash
python -m pip_audit
```

## Application Workflow

1. Upload a PDF or DOCX resume.
2. Extract and review the candidate profile.
3. Enter and save a target job description.
4. Run ATS compatibility analysis.
5. Review the ATS score and skill matches.
6. Explore personalized recommendations.
7. Generate evidence-based resume improvements.
8. Export the optimized resume as DOCX or PDF.

## Project Goals

ResumeIQ aims to simplify resume evaluation and help candidates identify gaps between their existing qualifications and job requirements.

The application emphasizes structured analysis, transparent recommendations and evidence-based resume improvements.

## Current Project Status

- Resume processing: Implemented
- Candidate profile extraction: Implemented
- Job description analysis: Implemented
- ATS scoring: Implemented
- Recommendations: Implemented
- Resume improvement: Implemented
- DOCX/PDF export: Implemented
- Streamlit frontend: Implemented
- Automated tests: 568 passed at the latest recorded run
- Security audit: No known vulnerabilities at the latest recorded audit

## Disclaimer

ResumeIQ provides automated resume analysis and suggestions. Its scores are estimates and do not guarantee interview selection or ATS acceptance.

Candidates should verify all generated changes before submitting a resume.

## Author

Developed as a personal software engineering project.
