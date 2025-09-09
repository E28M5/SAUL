from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class ComplianceFramework(str, Enum):
    """Supported compliance frameworks"""
    SOX = "sox"
    FCPA = "fcpa"
    GDPR = "gdpr"
    CSRD = "csrd"


class RiskLevel(str, Enum):
    """Risk assessment levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EntityType(str, Enum):
    """Types of entities in the compliance context"""
    SUBSIDIARY = "subsidiary"
    DEPARTMENT = "department"
    SYSTEM = "system"
    PROCESS = "process"
    CONTROL = "control"
    DOCUMENT = "document"


class ComplianceControl(BaseModel):
    """A compliance control definition"""
    id: str
    framework: ComplianceFramework
    name: str
    description: str
    requirements: List[str]
    evidence_types: List[str]
    risk_level: RiskLevel
    applicable_entities: List[str] = Field(default_factory=list)
    geography: Optional[str] = None
    
    
class ComplianceObligation(BaseModel):
    """A compliance obligation"""
    id: str
    framework: ComplianceFramework
    name: str
    description: str
    controls: List[str]  # Control IDs
    deadline: Optional[datetime] = None
    geography: str
    entities: List[str] = Field(default_factory=list)


class Entity(BaseModel):
    """A business entity (subsidiary, department, system, etc.)"""
    id: str
    name: str
    type: EntityType
    geography: str
    parent_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Document(BaseModel):
    """A corporate document"""
    id: str
    title: str
    content: Optional[str] = None
    document_type: str
    source: str
    entities: List[str] = Field(default_factory=list)
    frameworks: List[ComplianceFramework] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    embedding: Optional[List[float]] = None


class AuditFinding(BaseModel):
    """A compliance audit finding"""
    id: str
    control_id: str
    entity_id: str
    description: str
    risk_level: RiskLevel
    evidence: List[str]  # Document IDs
    recommendations: List[str]
    status: str = "open"
    created_at: datetime
    

class SimulationScenario(BaseModel):
    """A what-if simulation scenario"""
    id: str
    name: str
    description: str
    changes: Dict[str, Any]  # Changes to apply
    affected_entities: List[str]
    predicted_impacts: List[str]
    created_at: datetime