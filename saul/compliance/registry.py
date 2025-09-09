"""
Compliance Framework Registry
Aggregates all compliance frameworks for cross-walking and unified access
"""
from typing import Dict, List
from ..models.compliance import ComplianceControl, ComplianceObligation, ComplianceFramework

from .sox import SOX_CONTROLS, SOX_OBLIGATIONS
from .fcpa import FCPA_CONTROLS, FCPA_OBLIGATIONS
from .gdpr import GDPR_CONTROLS, GDPR_OBLIGATIONS
from .csrd import CSRD_CONTROLS, CSRD_OBLIGATIONS


class ComplianceRegistry:
    """Central registry for all compliance frameworks"""
    
    def __init__(self):
        self.controls: Dict[str, ComplianceControl] = {}
        self.obligations: Dict[str, ComplianceObligation] = {}
        self._load_frameworks()
    
    def _load_frameworks(self):
        """Load all compliance frameworks"""
        # Load controls
        self.controls.update(SOX_CONTROLS)
        self.controls.update(FCPA_CONTROLS)
        self.controls.update(GDPR_CONTROLS)
        self.controls.update(CSRD_CONTROLS)
        
        # Load obligations
        self.obligations.update(SOX_OBLIGATIONS)
        self.obligations.update(FCPA_OBLIGATIONS)
        self.obligations.update(GDPR_OBLIGATIONS)
        self.obligations.update(CSRD_OBLIGATIONS)
    
    def get_controls_by_framework(self, framework: ComplianceFramework) -> Dict[str, ComplianceControl]:
        """Get all controls for a specific framework"""
        return {k: v for k, v in self.controls.items() if v.framework == framework}
    
    def get_obligations_by_framework(self, framework: ComplianceFramework) -> Dict[str, ComplianceObligation]:
        """Get all obligations for a specific framework"""
        return {k: v for k, v in self.obligations.items() if v.framework == framework}
    
    def get_controls_by_geography(self, geography: str) -> Dict[str, ComplianceControl]:
        """Get all controls applicable to a specific geography"""
        return {k: v for k, v in self.controls.items() 
                if v.geography is None or v.geography == geography or geography in (v.geography or "")}
    
    def crosswalk_controls(self, source_control_id: str) -> List[ComplianceControl]:
        """Find related controls across frameworks (basic implementation)"""
        source_control = self.controls.get(source_control_id)
        if not source_control:
            return []
        
        related = []
        for control in self.controls.values():
            if (control.id != source_control_id and 
                self._controls_related(source_control, control)):
                related.append(control)
        
        return related
    
    def _controls_related(self, control1: ComplianceControl, control2: ComplianceControl) -> bool:
        """Determine if two controls are related (simple keyword matching)"""
        # This is a basic implementation - in practice would use more sophisticated matching
        keywords1 = set(control1.name.lower().split() + control1.description.lower().split())
        keywords2 = set(control2.name.lower().split() + control2.description.lower().split())
        
        common_keywords = keywords1.intersection(keywords2)
        return len(common_keywords) >= 2  # Simple threshold
    
    def get_all_frameworks(self) -> List[ComplianceFramework]:
        """Get list of all supported frameworks"""
        return list(ComplianceFramework)


# Global registry instance
compliance_registry = ComplianceRegistry()