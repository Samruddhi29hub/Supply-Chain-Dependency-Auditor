"""Risk scoring module for Supply Chain Dependency Auditor."""
from collections import Counter
from typing import Any, Dict, List
SEVERITY_WEIGHTS = {
    "CRITICAL": 25,
    "HIGH": 15,
    "MEDIUM": 8,
    "LOW": 3,
}
def get_risk_level(score: int) -> str:
    """Map a 0-100 risk score to a risk label."""
    if score >= 75:
        return "CRITICAL"
    if score >= 50:
        return "HIGH"
    if score >= 25:
        return "MEDIUM"
    return "LOW"
def calculate_risk_summary(findings: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute overall risk score, risk level, and finding counts."""
    severity_counts = Counter(
        (item.get("severity") or "LOW").upper() for item in findings
    )
    type_counts = Counter(
        (item.get("type") or "unknown").lower() for item in findings
    )
    raw_score = sum(
        SEVERITY_WEIGHTS.get(sev, 0) * count
        for sev, count in severity_counts.items()
    )
    risk_score = min(100, raw_score)
    return {
        "risk_score": risk_score,
        "risk_level": get_risk_level(risk_score),
        "total_findings": len(findings),
        "severity_counts": {
            "CRITICAL": severity_counts.get("CRITICAL", 0),
            "HIGH": severity_counts.get("HIGH", 0),
            "MEDIUM": severity_counts.get("MEDIUM", 0),
            "LOW": severity_counts.get("LOW", 0),
        },
        "type_counts": dict(type_counts),
    }
if __name__ == "__main__":
    import json
    from pathlib import Path
    sample_path = Path("samples/mock_scan.json")
    data = json.loads(sample_path.read_text(encoding="utf-8"))
    summary = calculate_risk_summary(data.get("findings", []))
    print(json.dumps(summary, indent=2))
