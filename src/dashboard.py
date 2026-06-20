import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="SDA Metadata Governance Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load Data

@st.cache_data
def load_data():

    metadata = pd.read_csv(
        "data/metadata_submissions.csv"
    )

    compliance = pd.read_csv(
        "data/processed/compliance_report.csv"
    )

    quality_flags = pd.read_csv(
        "data/processed/quality_flags.csv"
    )

    dpdp = pd.read_csv(
        "data/processed/dpdp_compliance_issues.csv"
    )

    return (
        metadata,
        compliance,
        quality_flags,
        dpdp
    )

metadata, compliance, quality_flags, dpdp = load_data()

# OVERVIEW

st.title("📊 SDA Metadata Governance Dashboard")

total_submissions = len(metadata)

approved = compliance["approved"].sum()

pending = compliance["pending"].sum()

approved_pct = round(
    approved / total_submissions * 100,
    1
)

pending_pct = round(
    pending / total_submissions * 100,
    1
)

dpdp_issues = len(dpdp)

st.header("Panel 1: Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Submissions",
    total_submissions
)

col2.metric(
    "Approved",
    approved,
    f"{approved_pct}%"
)

col3.metric(
    "Pending",
    pending,
    f"{pending_pct}%"
)

col4.metric(
    "DPDP Issues",
    dpdp_issues
)

st.divider()

# DEPARTMENT STATUS

st.header("Panel 2: Department Status")

departments = sorted(
    compliance["department"].unique()
)

selected_dept = st.multiselect(
    "Filter Department",
    departments,
    default=departments
)

filtered = compliance[
    compliance["department"].isin(selected_dept)
]

st.dataframe(
    filtered,
    use_container_width=True
)

fig_dept = px.bar(
    filtered,
    x="department",
    y="approval_rate_percent",
    title="Approval Rate by Department",
    text="approval_rate_percent"
)

st.plotly_chart(
    fig_dept,
    use_container_width=True
)

st.divider()


# ISSUE BREAKDOWN


st.header("Panel 3: Issue Breakdown")

issue_counts = {}

for issue_list in quality_flags["issues"]:

    for issue in str(issue_list).split(","):

        issue = issue.strip()

        if issue:

            issue_counts[issue] = (
                issue_counts.get(issue, 0) + 1
            )

issue_df = pd.DataFrame(
    issue_counts.items(),
    columns=["Issue", "Count"]
)

issue_df = issue_df.sort_values(
    "Count",
    ascending=False
)

fig_issue = px.bar(
    issue_df,
    x="Issue",
    y="Count",
    title="Most Common Quality Issues"
)

st.plotly_chart(
    fig_issue,
    use_container_width=True
)

st.dataframe(
    issue_df,
    use_container_width=True
)

st.divider()

# DPDP TRACKER


st.header("Panel 4: DPDP Flag Tracker")

if len(dpdp) > 0:

    def highlight(row):

        if (
            row["classification_valid"] == False
            or row["steward_assigned"] == False
        ):
            return [
                "background-color:"
            ] * len(row)

        return [""] * len(row)

    st.dataframe(
        dpdp.style.apply(
            highlight,
            axis=1
        ),
        use_container_width=True
    )

else:

    st.success(
        "No DPDP compliance issues found."
    )

st.divider()

st.caption(
    "Analysis By Data Analyst - Harsh Kumar"
)