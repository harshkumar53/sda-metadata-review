import pandas as pd  
import numpy as np
import os
from datetime import datetime

# =====================================================
# Configuration
# =====================================================

METADATA_FILE = "data/metadata_submissions.csv"
COMPLIANCE_FILE = "data/compliance_tracker.csv"

OUTPUT_DIR = "data/processed"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# =====================================================
# Load Data
# =====================================================

metadata = pd.read_csv(METADATA_FILE, dtype=str)
tracker = pd.read_csv(COMPLIANCE_FILE, dtype=str)

metadata.columns = metadata.columns.str.strip()
tracker.columns = tracker.columns.str.strip()

# =====================================================
# Helper Functions
# =====================================================

VALID_CLASSIFICATIONS = [
    "Public",
    "Restricted",
    "Confidential"
]


def is_valid_date(date_str):
    """
    Check YYYY-MM-DD format.
    """
    try:
        datetime.strptime(str(date_str), "%Y-%m-%d")
        return True
    except:
        return False


def check_record_count(record_count, dataset_type=None):
    """
    Blank record_count allowed only for live API datasets.
    """
    if pd.isna(record_count) or str(record_count).strip() == "":
        if dataset_type and str(dataset_type).lower() == "live api":
            return True
        return False

    try:
        return int(float(record_count)) > 0
    except:
        return False


# =====================================================
# Quality Checks
# =====================================================

quality_results = []

for _, row in metadata.iterrows():

    issues = []

    # ---------------------------
    # Data owner present
    # ---------------------------
    owner = row.get("data_owner_name", "")

    if pd.isna(owner) or str(owner).strip() == "":
        issues.append("Data owner missing")

    # ---------------------------
    # Description adequate
    # ---------------------------
    desc = row.get("description", "")

    if pd.isna(desc) or len(str(desc).strip()) < 20:
        issues.append("Description inadequate")

    # ---------------------------
    # Classification present
    # ---------------------------
    classification = str(
        row.get("data_classification", "")
    ).strip()

    if classification not in VALID_CLASSIFICATIONS:
        issues.append("Invalid classification")

    # ---------------------------
    # DPDP consistency
    # ---------------------------
    dpdp = str(
        row.get("dpdp_personal_data", "")
    ).strip()

    if (
        dpdp.lower() == "yes"
        and classification == "Public"
    ):
        issues.append("DPDP classification mismatch")

    # ---------------------------
    # last_updated format
    # ---------------------------
    last_updated = row.get("last_updated", "")

    if not is_valid_date(last_updated):
        issues.append("Invalid last_updated date")

    # ---------------------------
    # record_count check
    # ---------------------------
    dataset_type = row.get("dataset_type", "")

    if not check_record_count(
        row.get("record_count"),
        dataset_type
    ):
        issues.append("Invalid record_count")

    # ---------------------------
    # submitted_on format
    # ---------------------------
    submitted_on = row.get("submitted_on", "")

    if not is_valid_date(submitted_on):
        issues.append("Invalid submitted_on date")

    quality_results.append({
        "submission_id": row.get("submission_id"),
        "department": row.get("department"),
        "dataset_title": row.get("dataset_title"),
        "issues": ", ".join(issues),
        "issue_count": len(issues)
    })

# =====================================================
# Create Quality DataFrames
# =====================================================

quality_df = pd.DataFrame(quality_results)

quality_flags = quality_df[
    quality_df["issue_count"] > 0
].copy()

clean_ids = quality_df[
    quality_df["issue_count"] == 0
]["submission_id"]

clean_submissions = metadata[
    metadata["submission_id"].isin(clean_ids)
].copy()

# =====================================================
# Save Outputs
# =====================================================

quality_flags.drop(
    columns=["issue_count"],
    inplace=True
)

quality_flags.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "quality_flags.csv"
    ),
    index=False
)

clean_submissions.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "clean_submissions.csv"
    ),
    index=False
)

# =====================================================
# Compliance Cross-check
# =====================================================

tracker["submission_id"] = tracker[
    "submission_id"
].astype(str)

quality_flags["submission_id"] = quality_flags[
    "submission_id"
].astype(str)

clean_submissions["submission_id"] = clean_submissions[
    "submission_id"
].astype(str)

# -----------------------------------------------------
# Potentially Mis-approved
# Approved in tracker but failed quality checks
# -----------------------------------------------------

approved_tracker = tracker[
    tracker["final_status"]
    .str.lower()
    .eq("approved")
]

mis_approved = approved_tracker.merge(
    quality_flags,
    on="submission_id",
    how="inner"
)

# -----------------------------------------------------
# Potentially Ready to Approve
# Pending in tracker but passes all checks
# -----------------------------------------------------

pending_tracker = tracker[
    tracker["final_status"]
    .str.lower()
    .eq("pending")
]

ready_to_approve = pending_tracker.merge(
    clean_submissions[
        ["submission_id"]
    ],
    on="submission_id",
    how="inner"
)

# -----------------------------------------------------
# Summary Counts
# -----------------------------------------------------

correct_approved = approved_tracker[
    approved_tracker["submission_id"].isin(
        clean_submissions["submission_id"]
    )
]

correct_pending = pending_tracker[
    pending_tracker["submission_id"].isin(
        quality_flags["submission_id"]
    )
]

summary_table = pd.DataFrame({
    "Category": [
        "Correctly Approved",
        "Correctly Pending",
        "Potentially Mis-Approved",
        "Potentially Ready To Approve"
    ],
    "Count": [
        len(correct_approved),
        len(correct_pending),
        len(mis_approved),
        len(ready_to_approve)
    ]
})

print("\nCompliance Summary")
print(summary_table)

# =====================================================
# Most Common Issues
# =====================================================

issue_counter = {}

for issue_list in quality_flags["issues"]:
    for issue in str(issue_list).split(","):
        issue = issue.strip()

        if issue:
            issue_counter[issue] = (
                issue_counter.get(issue, 0) + 1
            )

issue_summary = (
    pd.DataFrame(
        issue_counter.items(),
        columns=["Issue", "Count"]
    )
    .sort_values(
        "Count",
        ascending=False
    )
)

# =====================================================
# Generate Review Report
# =====================================================

report = []

report.append("SDA Metadata Quality Review")
report.append("=" * 40)
report.append("")

report.append(
    f"Total submissions: {len(metadata)}"
)

report.append(
    f"Passed checks: {len(clean_submissions)}"
)

report.append(
    f"Failed checks: {len(quality_flags)}"
)

report.append("")

report.append("Most Common Issues:")

for _, row in issue_summary.iterrows():
    report.append(
        f"- {row['Issue']}: {row['Count']}"
    )

report.append("")
report.append(
    f"Potentially Mis-Approved: {len(mis_approved)}"
)

report.append(
    f"Potentially Ready To Approve: {len(ready_to_approve)}"
)

with open(
    os.path.join(
        OUTPUT_DIR,
        "review_summary.txt"
    ),
    "w",
    encoding="utf-8"
) as f:
    f.write("\n".join(report))

# =====================================================
# Optional Detailed Outputs
# =====================================================

mis_approved.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "potentially_misapproved.csv"
    ),
    index=False
)

ready_to_approve.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "ready_to_approve.csv"
    ),
    index=False
)

summary_table.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "compliance_summary.csv"
    ),
    index=False
)

print("\nFiles saved successfully.")
print(f"Output directory: {OUTPUT_DIR}")