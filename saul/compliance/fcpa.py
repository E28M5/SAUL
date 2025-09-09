"""
FCPA (Foreign Corrupt Practices Act) Compliance Framework
"""
from typing import Dict, List
from ..models.compliance import ComplianceControl, ComplianceObligation, ComplianceFramework, RiskLevel


FCPA_CONTROLS: Dict[str, ComplianceControl] = {
    "FCPA_ANTI_BRIBERY": ComplianceControl(
        id="FCPA_ANTI_BRIBERY",
        framework=ComplianceFramework.FCPA,
        name="Anti-Bribery Controls",
        description="Controls to prevent bribery of foreign officials",
        requirements=[
            "Written anti-bribery policies",
            "Training for employees and third parties",
            "Due diligence on business partners",
            "Monitoring and auditing of payments"
        ],
        evidence_types=[
            "Anti-bribery policies and procedures",
            "Training records and materials",
            "Third-party due diligence reports",
            "Payment monitoring logs"
        ],
        risk_level=RiskLevel.CRITICAL
    ),
    "FCPA_BOOKS_RECORDS": ComplianceControl(
        id="FCPA_BOOKS_RECORDS",
        framework=ComplianceFramework.FCPA,
        name="Books and Records Accuracy",
        description="Maintain accurate books, records, and accounts",
        requirements=[
            "Accurate financial records",
            "Proper internal accounting controls", 
            "Regular reconciliation procedures",
            "Documentation of all transactions"
        ],
        evidence_types=[
            "Financial statements and ledgers",
            "Internal control documentation",
            "Reconciliation reports",
            "Transaction documentation"
        ],
        risk_level=RiskLevel.HIGH
    ),
    "FCPA_THIRD_PARTY": ComplianceControl(
        id="FCPA_THIRD_PARTY",
        framework=ComplianceFramework.FCPA,
        name="Third Party Risk Management",
        description="Due diligence and monitoring of third parties and business partners",
        requirements=[
            "Third-party due diligence procedures",
            "Contract provisions and representations",
            "Ongoing monitoring and auditing",
            "Training for business partners"
        ],
        evidence_types=[
            "Due diligence questionnaires",
            "Contract templates with FCPA clauses",
            "Monitoring reports",
            "Training certifications"
        ],
        risk_level=RiskLevel.HIGH
    )
}


FCPA_OBLIGATIONS: Dict[str, ComplianceObligation] = {
    "FCPA_COMPLIANCE_PROGRAM": ComplianceObligation(
        id="FCPA_COMPLIANCE_PROGRAM",
        framework=ComplianceFramework.FCPA,
        name="Comprehensive FCPA Compliance Program",
        description="Implement and maintain effective FCPA compliance program",
        controls=["FCPA_ANTI_BRIBERY", "FCPA_BOOKS_RECORDS", "FCPA_THIRD_PARTY"],
        geography="Global",
        entities=[]
    )
}