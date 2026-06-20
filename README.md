# SDA Metadata Review and Compliance Dashboard

## Overview

This project reviews metadata submissions received by the SDA, identifies data quality issues, evaluates compliance status, and provides an interactive dashboard for monitoring registry progress.

The solution includes:

* Metadata quality validation
* Compliance analysis and tracking
* DPDP compliance checks
* Interactive Streamlit dashboard
* Progress reporting and stakeholder communications

---

# Live Dashboard URL

**Dashboard:** https://your-dashboard-url.streamlit.app

> Replace the URL above with your deployed Streamlit Community Cloud link after deployment.

---

# Project Structure

```text
sda-metadata-review/
│
├── src/
│   ├── quality_review.py
│   ├── compliance_analysis.py
│   └── dashboard.py
│
├── data/
│   ├── metadata_submissions.csv
│   ├── compliance_tracker.csv
│   └── processed/
│       ├── quality_flags.csv
│       ├── clean_submissions.csv
│       ├── compliance_report.csv
│       ├── dpdp_compliance_issues.csv
│       └── review_summary.txt
│
├── outputs/
│   ├── monthly_progress_report.md
│   └── followup_email_draft.md
│
├── requirements.txt
└── README.md
```

---

# Environment Setup

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# How to Run Each Script

## 1. Quality Review

Performs metadata validation checks and identifies submissions that fail SDA standards.

```bash
python src/quality_review.py
```

Outputs:

```text
data/processed/quality_flags.csv
data/processed/clean_submissions.csv
data/processed/review_summary.txt
```

---

## 2. Compliance Analysis

Generates department-level compliance metrics and DPDP compliance checks.

```bash
python src/compliance_analysis.py
```

Outputs:

```text
data/processed/compliance_report.csv
data/processed/dpdp_compliance_issues.csv
```

---

## 3. Run Dashboard Locally

Start the Streamlit dashboard:

```bash
streamlit run src/dashboard.py
```

Default local URL:

```text
http://localhost:8501
```

---

# Dashboard Features

## Panel 1: Overview

Displays:

* Total submissions
* Approved submissions
* Pending submissions
* Approval percentage
* DPDP issue count

## Panel 2: Department Status

Interactive department-level compliance table showing:

* Datasets submitted
* Approved
* Pending
* Approval rate

Supports filtering and sorting.

## Panel 3: Issue Breakdown

Visualizes the most common metadata quality issues across pending submissions.

## Panel 4: DPDP Flag Tracker

Shows all datasets containing personal data and highlights:

* Incorrect classification
* Missing Data Steward assignment

---

# Data Quality Decisions and Assumptions

Several quality rules required interpretation during implementation.

## Description Adequacy

A description is considered valid only when:

* Not blank
* Contains at least 20 characters

This follows the SDA specification directly.

## Valid Classifications

Only the following values are accepted:

* Public
* Restricted
* Confidential

Any variation, abbreviation, or spelling difference is treated as invalid.

## DPDP Classification Rule

Where:

```text
dpdp_personal_data = Yes
```

the dataset classification must be:

```text
Restricted
or
Confidential
```

Datasets marked as Public are flagged as non-compliant.

## Record Count

Record count must be a positive integer.

Blank values are accepted only when the dataset type is identified as a live API.

## Date Validation

Dates must strictly follow:

```text
YYYY-MM-DD
```

Alternative formats such as:

```text
DD/MM/YYYY
MM-DD-YYYY
25 Apr 2026
```

are treated as invalid.

## Data Steward Assignment

A Data Steward is considered assigned when the relevant field contains a non-empty value.

Blank strings and null values are treated as unassigned.

---

# Compliance Analysis Logic

Departments are classified using the status provided in the compliance tracker.

Approval Rate:

```text
Approved Submissions
---------------------
Total Submissions
```

Departments are sorted by approval rate in ascending order to highlight areas requiring attention.

A department is flagged as having unresolved follow-up activity when:

* A submission remains pending
* No response has been received
* More than 7 days have elapsed since follow-up

---

# Future Improvements

With additional time, the following enhancements would be implemented:

## Automated Reporting

* Scheduled report generation
* Automated email distribution

## Dashboard Enhancements

* Trend analysis over time
* Department comparison views
* Export to PDF and Excel

## Data Validation Framework

* Configurable validation rules
* Rule management interface
* Validation audit logging

## User Experience Improvements

* Advanced filtering
* Search functionality
* Drill-down views for individual submissions

## Cloud Data Pipeline

* Automated ingestion from source systems
* Incremental updates
* Database-backed storage instead of CSV files

---

# Technology Stack

* Python 3.x
* Pandas
* NumPy
* Streamlit
* Plotly
* OpenPyXL

---

# Author

Harsh Kumar

MCA | Data Analyst

Skills: Python, SQL, Power BI, Advance Excel, PowerPoint, Data Analytics, Data Governance Reporting
