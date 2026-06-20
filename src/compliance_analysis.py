import pandas as pd
import numpy as np
import os
from datetime import datetime

# Configuration

METADATA_FILE = "data/metadata_submissions.csv"
COMPLIANCE_FILE = "data/compliance_tracker.csv"

OUTPUT_DIR = "data/processed"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load Data

metadata = pd.read_csv(METADATA_FILE, dtype=str)
tracker = pd.read_csv(COMPLIANCE_FILE, dtype=str)

metadata.columns = metadata.columns.str.strip()
tracker.columns = tracker.columns.str.strip()

# Standardize IDs
metadata["submission_id"] = metadata["submission_id"].astype(str)
tracker["submission_id"] = tracker["submission_id"].astype(str)

# Merge Data

df = metadata.merge(
    tracker,
    on="submission_id",
    how="left",
    suffixes=("", "_tracker")
)

# Date Handling

today = pd.Timestamp.today()

for col in ["follow_up_sent_date", "last_response_date"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

# 2.1 Department-Level Compliance Table

department_rows = []

for dept in df["department"].dropna().unique():

    dept_df = df[df["department"] == dept]

    total = len(dept_df)

    approved = len(
        dept_df[
            dept_df["final_status"]
            .str.lower()
            .eq("approved")
        ]
    )

    pending_df = dept_df[
        dept_df["final_status"]
        .str.lower()
        .eq("pending")
    ]

    pending = len(pending_df)

    approval_rate = round(
        (approved / total) * 100, 2
    ) if total > 0 else 0

    # Follow-up status

    if pending == 0:
        followup_status = "Yes"

    else:

        followups_sent = pending_df[
            "follow_up_sent_date"
        ].notna().sum()

        if followups_sent == pending:
            followup_status = "Yes"

        elif followups_sent == 0:
            followup_status = "No"

        else:
            followup_status = "Partial"

    # No response after 7+ days

    no_response_flag = "No"

    if pending > 0 and "follow_up_sent_date" in pending_df.columns:

        no_response = pending_df[
            (
                pending_df["last_response_date"].isna()
            )
            &
            (
                (today - pending_df["follow_up_sent_date"])
                .dt.days >= 7
            )
        ]

        if len(no_response) > 0:
            no_response_flag = "Yes"

    department_rows.append({
        "department": dept,
        "datasets_submitted": total,
        "approved": approved,
        "pending": pending,
        "approval_rate_percent": approval_rate,
        "follow_up_sent_for_all_pending": followup_status,
        "pending_no_response_7plus_days": no_response_flag
    })

# Create Department Report

compliance_report = pd.DataFrame(
    department_rows
)

compliance_report = compliance_report.sort_values(
    by="approval_rate_percent",
    ascending=True
)

# Save Compliance Report

compliance_report.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "compliance_report.csv"
    ),
    index=False
)

# 2.2 Issue Type Analysis

pending_df = df[
    df["final_status"]
    .str.lower()
    .eq("pending")
].copy()

issue_counts = {}

if "issues" in pending_df.columns:

    for issue_string in pending_df["issues"].dropna():

        issues = [
            x.strip()
            for x in str(issue_string).split(",")
        ]

        for issue in issues:

            issue_counts[issue] = (
                issue_counts.get(issue, 0) + 1
            )

issue_summary = pd.DataFrame(
    list(issue_counts.items()),
    columns=["issue_type", "count"]
).sort_values(
    by="count",
    ascending=False
)

print("\n=== Most Common Issues ===")
print(issue_summary)

# Highest Non-Response Issue

nonresponse_stats = []

if "issues" in pending_df.columns:

    for issue in issue_counts.keys():

        subset = pending_df[
            pending_df["issues"]
            .str.contains(issue, na=False)
        ]

        total_issue = len(subset)

        no_response = len(
            subset[
                subset["last_response_date"].isna()
            ]
        )

        rate = (
            round(no_response / total_issue * 100, 2)
            if total_issue > 0
            else 0
        )

        nonresponse_stats.append({
            "issue_type": issue,
            "non_response_rate": rate
        })

    nonresponse_df = pd.DataFrame(
        nonresponse_stats
    ).sort_values(
        by="non_response_rate",
        ascending=False
    )

    print("\n=== Highest Non-Response Issues ===")
    print(nonresponse_df.head())

# 2.3 DPDP Compliance Check

personal_data_df = df[
    df["dpdp_personal_data"]
    .str.lower()
    .eq("yes")
].copy()

personal_data_df["classification_valid"] = (
    personal_data_df["data_classification"]
    .isin(["Restricted", "Confidential"])
)

steward_col = None

possible_cols = [
    "data_steward",
    "data_steward_name",
    "assigned_data_steward"
]

for col in possible_cols:
    if col in personal_data_df.columns:
        steward_col = col
        break

if steward_col:

    personal_data_df["steward_assigned"] = (
        personal_data_df[steward_col]
        .notna()
        &
        (
            personal_data_df[steward_col]
            .astype(str)
            .str.strip() != ""
        )
    )

else:
    personal_data_df["steward_assigned"] = False

dpdp_issues = personal_data_df[
    ~(
        personal_data_df["classification_valid"]
        &
        personal_data_df["steward_assigned"]
    )
]

dpdp_summary = dpdp_issues[
    [
        "submission_id",
        "department",
        "dataset_title",
        "data_classification",
        "classification_valid",
        "steward_assigned"
    ]
]

dpdp_summary.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "dpdp_compliance_issues.csv"
    ),
    index=False
)

print("\n=== DPDP Compliance Issues ===")
print(dpdp_summary)

# Final Summary

print("\nCompliance Analysis Complete")

print(
    f"Department Report Saved: "
    f"{OUTPUT_DIR}/compliance_report.csv"
)

print(
    f"DPDP Issues Saved: "
    f"{OUTPUT_DIR}/dpdp_compliance_issues.csv"
)