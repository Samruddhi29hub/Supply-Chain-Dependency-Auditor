"""JSON and HTML report exporters for Supply Chain Dependency Auditor."""
import json
from pathlib import Path
from typing import Any, Dict
from jinja2 import Template
from risk_scorer import calculate_risk_summary
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Supply Chain Audit Report - {{ project_name }}</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; color: #1f2937; }
    .header { border-bottom: 2px solid #e5e7eb; padding-bottom: 12px; margin-bottom: 20px; }
    .score-box { display: inline-block; padding: 10px 18px; border-radius: 8px; color: #fff; font-weight: bold; }
    .CRITICAL { background-color: #dc2626; }
    .HIGH { background-color: #ea580c; }
    .MEDIUM { background-color: #ca8a04; }
    .LOW { background-color: #16a34a; }
    table { width: 100%; border-collapse: collapse; margin-top: 16px; }
    th, td { border: 1px solid #d1d5db; padding: 8px 10px; text-align: left; font-size: 14px; }
    th { background-color: #f3f4f6; }
    .badge { padding: 3px 8px; border-radius: 4px; color: #fff; font-size: 12px; font-weight: bold; }
  </style>
</head>
<body>
  <div class="header">
    <h1>Supply Chain Dependency Audit Report</h1>
    <p><strong>Project:</strong> {{ project_name }} | <strong>Scanned:</strong> {{ scan_timestamp }} | <strong>Ecosystems:</strong> {{ ecosystems | join(", ") }}</p>
    <div class="score-box {{ summary.risk_level }}">
      Risk Score: {{ summary.risk_score }}/100 ({{ summary.risk_level }})
    </div>
  </div>
  <h2>Summary</h2>
  <ul>
    <li><strong>Total Packages:</strong> {{ total_packages }}</li>
    <li><strong>Total Findings:</strong> {{ summary.total_findings }}</li>
    <li><strong>Critical:</strong> {{ summary.severity_counts.CRITICAL }} |
        <strong>High:</strong> {{ summary.severity_counts.HIGH }} |
        <strong>Medium:</strong> {{ summary.severity_counts.MEDIUM }} |
        <strong>Low:</strong> {{ summary.severity_counts.LOW }}</li>
  </ul>
  <h2>Findings</h2>
  <table>
    <thead>
      <tr>
        <th>ID</th>
        <th>Package</th>
        <th>Version</th>
        <th>Ecosystem</th>
        <th>Type</th>
        <th>Severity</th>
        <th>Description</th>
        <th>Remediation</th>
      </tr>
    </thead>
    <tbody>
      {% for f in findings %}
      <tr>
        <td>{{ f.id }}</td>
        <td>{{ f.package }}</td>
        <td>{{ f.version }}</td>
        <td>{{ f.ecosystem }}</td>
        <td>{{ f.type }}</td>
        <td><span class="badge {{ f.severity }}">{{ f.severity }}</span></td>
        <td>{{ f.description }}{% if f.cve %} ({{ f.cve }}){% endif %}</td>
        <td>{{ f.remediation }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</body>
</html>
"""
def build_report_payload(scan_data: Dict[str, Any]) -> Dict[str, Any]:
    """Combine raw scan data with computed risk summary."""
    findings = scan_data.get("findings", [])
    summary = calculate_risk_summary(findings)
    return {
        "project_name": scan_data.get("project_name", "unknown-project"),
        "scan_timestamp": scan_data.get("scan_timestamp", ""),
        "ecosystems": scan_data.get("ecosystems", []),
        "total_packages": scan_data.get("total_packages", 0),
        "summary": summary,
        "findings": findings,
    }
def export_json_report(scan_data: Dict[str, Any]) -> str:
    """Return formatted JSON report string."""
    payload = build_report_payload(scan_data)
    return json.dumps(payload, indent=2)
def export_html_report(scan_data: Dict[str, Any]) -> str:
    """Render and return HTML report string."""
    payload = build_report_payload(scan_data)
    template = Template(HTML_TEMPLATE)
    return template.render(**payload)
if __name__ == "__main__":
    sample_path = Path("samples/mock_scan.json")
    data = json.loads(sample_path.read_text(encoding="utf-8"))
    Path("samples/sample_report.json").write_text(
        export_json_report(data), encoding="utf-8"
    )
    Path("samples/sample_report.html").write_text(
        export_html_report(data), encoding="utf-8"
    )
    print("Generated samples/sample_report.json and samples/sample_report.html")
