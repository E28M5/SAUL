"""
SOX (Sarbanes-Oxley Act) Compliance Framework
"""
from typing import Dict, List
from ..models.compliance import ComplianceControl, ComplianceObligation, ComplianceFramework, RiskLevel


SOX_CONTROLS: Dict[str, ComplianceControl] = {
    "SOX_302": ComplianceControl(
        id="SOX_302",
        framework=ComplianceFramework.SOX,
        name="Management Assessment of Internal Controls",
        description="CEO and CFO must assess and certify the effectiveness of internal controls over financial reporting",
        requirements=[
            "Management assessment of internal control effectiveness",
            "CEO and CFO certification",
            "Quarterly assessment and disclosure"
        ],
        evidence_types=[
            "Management assessment reports",
            "CEO/CFO certifications", 
            "Internal control testing documentation"
        ],
        risk_level=RiskLevel.HIGH
    ),
    "SOX_404": ComplianceControl(
        id="SOX_404",
        framework=ComplianceFramework.SOX,
        name="Management Assessment of Internal Controls Over Financial Reporting",
        description="Annual management assessment and auditor attestation of internal controls over financial reporting",
        requirements=[
            "Annual management assessment",
            "Independent auditor attestation",
            "Documentation of control deficiencies"
        ],
        evidence_types=[
            "Management assessment reports",
            "Auditor attestation reports",
            "Control deficiency documentation"
        ],
        risk_level=RiskLevel.CRITICAL
    ),
    "SOX_409": ComplianceControl(
        id="SOX_409",
        framework=ComplianceFramework.SOX,
        name="Real-time Disclosure",
        description="Companies must disclose material changes in financial condition rapidly",
        requirements=[
            "Real-time disclosure of material events",
            "Form 8-K filing within 4 business days",
            "Plain English disclosure requirements"
        ],
        evidence_types=[
            "Form 8-K filings",
            "Material event documentation",
            "Disclosure committee meeting minutes"
        ],
        risk_level=RiskLevel.HIGH
    )
}


SOX_OBLIGATIONS: Dict[str, ComplianceObligation] = {
    "SOX_ANNUAL_ASSESSMENT": ComplianceObligation(
        id="SOX_ANNUAL_ASSESSMENT",
        framework=ComplianceFramework.SOX,
        name="Annual Internal Control Assessment",
        description="Annual assessment and certification of internal controls over financial reporting",
        controls=["SOX_302", "SOX_404"],
        geography="US",
        entities=[]
    ),
    "SOX_QUARTERLY_CERTIFICATION": ComplianceObligation(
        id="SOX_QUARTERLY_CERTIFICATION",
        framework=ComplianceFramework.SOX,
        name="Quarterly Financial Certification",
        description="Quarterly CEO/CFO certification of financial statements and internal controls",
        controls=["SOX_302"],
        geography="US",
        entities=[]
    )
}