"""
CSRD (Corporate Sustainability Reporting Directive) Compliance Framework
"""
from typing import Dict, List
from ..models.compliance import ComplianceControl, ComplianceObligation, ComplianceFramework, RiskLevel


CSRD_CONTROLS: Dict[str, ComplianceControl] = {
    "CSRD_DOUBLE_MATERIALITY": ComplianceControl(
        id="CSRD_DOUBLE_MATERIALITY",
        framework=ComplianceFramework.CSRD,
        name="Double Materiality Assessment",
        description="Assess impact and financial materiality of sustainability matters",
        requirements=[
            "Impact materiality assessment",
            "Financial materiality assessment",
            "Stakeholder engagement",
            "Regular materiality updates"
        ],
        evidence_types=[
            "Materiality assessment reports",
            "Stakeholder engagement documentation",
            "Impact assessment studies",
            "Financial materiality analysis"
        ],
        risk_level=RiskLevel.HIGH
    ),
    "CSRD_SUSTAINABILITY_REPORTING": ComplianceControl(
        id="CSRD_SUSTAINABILITY_REPORTING",
        framework=ComplianceFramework.CSRD,
        name="Sustainability Reporting",
        description="Prepare comprehensive sustainability reports according to ESRS standards",
        requirements=[
            "ESRS compliance",
            "Quantitative and qualitative disclosures",
            "Value chain reporting",
            "Digital taxonomy alignment"
        ],
        evidence_types=[
            "Sustainability reports",
            "ESRS compliance documentation",
            "Value chain assessments",
            "Digital reporting files"
        ],
        risk_level=RiskLevel.HIGH
    ),
    "CSRD_ASSURANCE": ComplianceControl(
        id="CSRD_ASSURANCE",
        framework=ComplianceFramework.CSRD,
        name="External Assurance",
        description="Obtain independent assurance for sustainability information",
        requirements=[
            "Limited assurance engagement",
            "Qualified assurance provider",
            "Assurance scope definition",
            "Progress toward reasonable assurance"
        ],
        evidence_types=[
            "Assurance reports",
            "Assurance provider qualifications",
            "Engagement letters",
            "Assurance scope documentation"
        ],
        risk_level=RiskLevel.MEDIUM
    )
}


CSRD_OBLIGATIONS: Dict[str, ComplianceObligation] = {
    "CSRD_ANNUAL_REPORTING": ComplianceObligation(
        id="CSRD_ANNUAL_REPORTING",
        framework=ComplianceFramework.CSRD,
        name="Annual Sustainability Reporting",
        description="Publish annual sustainability report as part of management report",
        controls=["CSRD_DOUBLE_MATERIALITY", "CSRD_SUSTAINABILITY_REPORTING", "CSRD_ASSURANCE"],
        geography="EU",
        entities=[]
    )
}