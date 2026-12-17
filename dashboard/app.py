"""Streamlit dashboard for Supply Chain Dependency Auditor."""
import json
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
# Allow importing from the reports/ folder
ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
if str(REPORTS_DIR) not in sys.path:
    sys.path.insert(0, str(REPORTS_DIR))
from exporter import export_html_report, export_json_report
from risk_scorer import calculate_risk_summary
st.set_page_config(
    page_title="Supply Chain Dependency Auditor",
    page_icon="???",
    layout="wide",
)
st.title("??? Supply Chain Dependency Auditor")
st.caption("Dashboard, Risk Score & Reports Module (PGCP-ITISS-007)")
# Sidebar: upload scan JSON or use sample data
st.sidebar.header("Scan Data")
uploaded_file = st.sidebar.file_uploader("Upload scan JSON", type=["json"])
if uploaded_file is not None:
    scan_data = json.load(uploaded_file)
else:
    sample_path = ROOT_DIR / "samples" / "mock_scan.json"
    if not sample_path.exists():
        st.error("Sample file samples/mock_scan.json not found.")
        st.stop()
    scan_data = json.loads(sample_path.read_text(encoding="utf-8"))
    st.sidebar.info("Using samples/mock_scan.json")
findings = scan_data.get("findings", [])
summary = calculate_risk_summary(findings)
# Top KPI Row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Project", scan_data.get("project_name", "unknown"))
col2.metric("Total Packages", scan_data.get("total_packages", 0))
col3.metric("Total Findings", summary["total_findings"])
col4.metric("Risk Level", summary["risk_level"], f"{summary['risk_score']}/100")
st.divider()
# Charts Row: Gauge + Severity Bar + Finding Type Pie
chart_col1, chart_col2, chart_col3 = st.columns(3)
with chart_col1:
    gauge_fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=summary["risk_score"],
            title={"text": "Overall Risk Score"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#1f2937"},
                "steps": [
                    {"range": [0, 25], "color": "#16a34a"},
                    {"range": [25, 50], "color": "#ca8a04"},
                    {"range": [50, 75], "color": "#ea580c"},
                    {"range": [75, 100], "color": "#dc2626"},
                ],
            },
        )
    )
    gauge_fig.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(gauge_fig, use_container_width=True)
with chart_col2:
    sev_df = pd.DataFrame(
        [
            {"Severity": k, "Count": v}
            for k, v in summary["severity_counts"].items()
        ]
    )
    sev_fig = px.bar(
        sev_df,
        x="Severity",
        y="Count",
        title="Findings by Severity",
        color="Severity",
        color_discrete_map={
            "CRITICAL": "#dc2626",
            "HIGH": "#ea580c",
            "MEDIUM": "#ca8a04",
            "LOW": "#16a34a",
        },
    )
    sev_fig.update_layout(height=280, showlegend=False, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(sev_fig, use_container_width=True)
with chart_col3:
    if summary["type_counts"]:
        type_df = pd.DataFrame(
            [{"Type": k, "Count": v} for k, v in summary["type_counts"].items()]
        )
        type_fig = px.pie(
            type_df,
            names="Type",
            values="Count",
            title="Findings by Type",
            hole=0.4,
        )
        type_fig.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(type_fig, use_container_width=True)
st.divider()
# Filters & Findings Table
st.subheader("Detailed Findings")
if findings:
    df = pd.DataFrame(findings)
    filter_col1, filter_col2 = st.columns(2)
    selected_sev = filter_col1.multiselect(
        "Filter by Severity",
        options=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
        default=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
    )
    ecosystems = sorted(df["ecosystem"].dropna().unique().tolist())
    selected_eco = filter_col2.multiselect(
        "Filter by Ecosystem",
        options=ecosystems,
        default=ecosystems,
    )
    filtered_df = df[
        df["severity"].isin(selected_sev) & df["ecosystem"].isin(selected_eco)
    ]
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
else:
    st.success("No findings detected!")
st.divider()
# Download Reports
st.subheader("Export Reports")
dl_col1, dl_col2 = st.columns(2)
dl_col1.download_button(
    label="?? Download JSON Report",
    data=export_json_report(scan_data),
    file_name=f"{scan_data.get('project_name', 'audit')}_report.json",
    mime="application/json",
    use_container_width=True,
)
dl_col2.download_button(
    label="?? Download HTML Report",
    data=export_html_report(scan_data),
    file_name=f"{scan_data.get('project_name', 'audit')}_report.html",
    mime="text/html",
    use_container_width=True,
)
