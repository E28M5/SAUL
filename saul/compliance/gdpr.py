"""
GDPR (General Data Protection Regulation) Compliance Framework
"""
from typing import Dict, List
from ..models.compliance import ComplianceControl, ComplianceObligation, ComplianceFramework, RiskLevel


GDPR_CONTROLS: Dict[str, ComplianceControl] = {
    "GDPR_CONSENT": ComplianceControl(
        id="GDPR_CONSENT",
        framework=ComplianceFramework.GDPR,
        name="Consent Management",
        description="Obtain and manage valid consent for personal data processing",
        requirements=[
            "Clear and specific consent requests",
            "Easy withdrawal of consent",
            "Documentation of consent",
            "Age verification for minors"
        ],
        evidence_types=[
            "Consent forms and records",
            "Consent management system logs",
            "Privacy notices and policies",
            "Age verification procedures"
        ],
        risk_level=RiskLevel.HIGH
    ),
    "GDPR_DATA_SUBJECT_RIGHTS": ComplianceControl(
        id="GDPR_DATA_SUBJECT_RIGHTS",
        framework=ComplianceFramework.GDPR,
        name="Data Subject Rights",
        description="Enable and respond to data subject rights requests",
        requirements=[
            "Right to access procedures",
            "Right to rectification processes",
            "Right to erasure (right to be forgotten)",
            "Right to data portability",
            "Response within 30 days"
        ],
        evidence_types=[
            "Data subject request logs",
            "Response documentation",
            "Data portability outputs",
            "Deletion confirmation records"
        ],
        risk_level=RiskLevel.HIGH
    ),
    "GDPR_BREACH_NOTIFICATION": ComplianceControl(
        id="GDPR_BREACH_NOTIFICATION",
        framework=ComplianceFramework.GDPR,
        name="Data Breach Notification",
        description="Detect, assess, and report data breaches within required timeframes",
        requirements=[
            "Breach detection procedures",
            "72-hour notification to supervisory authority",
            "Individual notification when high risk",
            "Breach register maintenance"
        ],
        evidence_types=[
            "Breach detection logs",
            "Supervisory authority notifications",
            "Individual breach notifications",
            "Breach register documentation"
        ],
        risk_level=RiskLevel.CRITICAL
    ),
    "GDPR_DPO": ComplianceControl(
        id="GDPR_DPO",
        framework=ComplianceFramework.GDPR,
        name="Data Protection Officer",
        description="Appoint and maintain qualified Data Protection Officer",
        requirements=[
            "DPO appointment when required",
            "DPO independence and resources",
            "DPO contact information publication",
            "DPO involvement in data protection activities"
        ],
        evidence_types=[
            "DPO appointment documentation",
            "DPO qualification records",
            "Published contact information",
            "DPO activity reports"
        ],
        risk_level=RiskLevel.MEDIUM
    )
}


GDPR_OBLIGATIONS: Dict[str, ComplianceObligation] = {
    "GDPR_LAWFUL_PROCESSING": ComplianceObligation(
        id="GDPR_LAWFUL_PROCESSING",
        framework=ComplianceFramework.GDPR,
        name="Lawful Basis for Processing",
        description="Ensure all personal data processing has lawful basis under GDPR",
        controls=["GDPR_CONSENT"],
        geography="EU",
        entities=[]
    ),
    "GDPR_INDIVIDUAL_RIGHTS": ComplianceObligation(
        id="GDPR_INDIVIDUAL_RIGHTS",
        framework=ComplianceFramework.GDPR,
        name="Respect Individual Rights",
        description="Enable and honor data subject rights under GDPR",
        controls=["GDPR_DATA_SUBJECT_RIGHTS"],
        geography="EU",
        entities=[]
    ),
    "GDPR_SECURITY_BREACH": ComplianceObligation(
        id="GDPR_SECURITY_BREACH",
        framework=ComplianceFramework.GDPR,
        name="Security and Breach Management",
        description="Implement security measures and breach response procedures",
        controls=["GDPR_BREACH_NOTIFICATION"],
        geography="EU",
        entities=[]
    )
}