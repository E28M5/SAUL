"""
LLM Agent Service for SAUL
Provides AI-powered compliance analysis, findings explanation, and simulation
"""
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import json
from ..models.compliance import AuditFinding, ComplianceControl, Entity, Document, RiskLevel
from ..knowledge_graph.service import knowledge_graph
from ..compliance.registry import compliance_registry


@dataclass
class AgentResponse:
    """Response from an LLM agent"""
    content: str
    sources: List[str]
    confidence: float
    reasoning: str


class ComplianceAgent:
    """Base class for compliance analysis agents"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def analyze(self, context: Dict[str, Any]) -> AgentResponse:
        """Analyze compliance context and provide insights"""
        raise NotImplementedError


class FindingsExplanationAgent(ComplianceAgent):
    """Agent that explains audit findings and provides recommendations"""
    
    def __init__(self):
        super().__init__(
            "Findings Explanation Agent",
            "Explains compliance audit findings and provides actionable recommendations"
        )
    
    def analyze(self, context: Dict[str, Any]) -> AgentResponse:
        """Explain an audit finding with context and recommendations"""
        finding_id = context.get("finding_id")
        if not finding_id:
            return AgentResponse(
                content="No finding ID provided for analysis",
                sources=[],
                confidence=0.0,
                reasoning="Missing required finding_id parameter"
            )
        
        # Get finding from knowledge graph
        finding_node = knowledge_graph.graph.nodes.get(finding_id)
        if not finding_node:
            return AgentResponse(
                content=f"Finding {finding_id} not found in knowledge graph",
                sources=[],
                confidence=0.0,
                reasoning="Finding not found in system"
            )
        
        # Get related information
        control_id = finding_node.get("control_id")
        entity_id = finding_node.get("entity_id")
        risk_level = finding_node.get("risk_level")
        description = finding_node.get("description")
        
        # Get control details
        control = compliance_registry.controls.get(control_id)
        control_name = control.name if control else "Unknown Control"
        framework = control.framework.value if control else "Unknown Framework"
        
        # Get entity details
        entity_node = knowledge_graph.graph.nodes.get(entity_id)
        entity_name = entity_node.get("name", "Unknown Entity") if entity_node else "Unknown Entity"
        
        # Generate explanation
        explanation = self._generate_explanation(
            description, control_name, entity_name, framework, risk_level
        )
        
        # Get evidence sources
        sources = self._get_evidence_sources(finding_id)
        
        return AgentResponse(
            content=explanation,
            sources=sources,
            confidence=0.85,
            reasoning=f"Analysis based on {framework} control {control_name} for entity {entity_name}"
        )
    
    def _generate_explanation(self, description: str, control_name: str, 
                            entity_name: str, framework: str, risk_level: str) -> str:
        """Generate human-readable explanation of the finding"""
        risk_impact = {
            "low": "minimal impact on compliance posture",
            "medium": "moderate risk to compliance objectives", 
            "high": "significant compliance risk requiring attention",
            "critical": "severe compliance failure with immediate action required"
        }
        
        impact = risk_impact.get(risk_level.lower(), "unknown risk level")
        
        explanation = f"""
## Compliance Finding Analysis

**Finding:** {description}

**Context:**
- **Framework:** {framework}
- **Control:** {control_name}
- **Entity:** {entity_name}
- **Risk Level:** {risk_level.upper()}

**Impact Assessment:**
This finding represents {impact}. The identified gap in the {control_name} control within {entity_name} could potentially expose the organization to regulatory scrutiny and operational risks under the {framework} framework.

**Recommended Actions:**
1. **Immediate:** Review and document the current state of controls in {entity_name}
2. **Short-term:** Implement corrective measures to address the specific control gap
3. **Long-term:** Establish ongoing monitoring and testing procedures
4. **Documentation:** Update compliance documentation and evidence collection processes

**Next Steps:**
- Assign responsible parties for remediation
- Set target completion dates
- Establish verification procedures
- Update risk assessments as needed
        """
        
        return explanation.strip()
    
    def _get_evidence_sources(self, finding_id: str) -> List[str]:
        """Get evidence document sources for the finding"""
        sources = []
        
        # Get evidence relationships from knowledge graph
        for target in knowledge_graph.graph.successors(finding_id):
            edge_data = knowledge_graph.graph.get_edge_data(finding_id, target)
            for edge in edge_data.values():
                if edge.get('type') == 'EVIDENCES':
                    target_node = knowledge_graph.graph.nodes.get(target)
                    if target_node and target_node.get('type') == 'document':
                        title = target_node.get('title', target)
                        sources.append(f"{title} ({target})")
        
        return sources


class CrosswalkAgent(ComplianceAgent):
    """Agent that identifies relationships between compliance frameworks"""
    
    def __init__(self):
        super().__init__(
            "Framework Crosswalk Agent", 
            "Maps relationships and overlaps between different compliance frameworks"
        )
    
    def analyze(self, context: Dict[str, Any]) -> AgentResponse:
        """Analyze crosswalk between compliance frameworks"""
        control_id = context.get("control_id")
        if not control_id:
            return AgentResponse(
                content="No control ID provided for crosswalk analysis",
                sources=[],
                confidence=0.0,
                reasoning="Missing required control_id parameter"
            )
        
        # Get the source control
        source_control = compliance_registry.controls.get(control_id)
        if not source_control:
            return AgentResponse(
                content=f"Control {control_id} not found",
                sources=[],
                confidence=0.0,
                reasoning="Control not found in registry"
            )
        
        # Find related controls across frameworks
        related_controls = compliance_registry.crosswalk_controls(control_id)
        
        # Generate crosswalk analysis
        analysis = self._generate_crosswalk_analysis(source_control, related_controls)
        
        sources = [f"{control.framework.value}:{control.id}" for control in related_controls]
        
        return AgentResponse(
            content=analysis,
            sources=sources,
            confidence=0.75,
            reasoning=f"Crosswalk analysis for {source_control.framework.value} control {control_id}"
        )
    
    def _generate_crosswalk_analysis(self, source_control: ComplianceControl, 
                                   related_controls: List[ComplianceControl]) -> str:
        """Generate crosswalk analysis between frameworks"""
        analysis = f"""
## Framework Crosswalk Analysis

**Source Control:** {source_control.framework.value} - {source_control.name}

**Description:** {source_control.description}

**Related Controls Across Frameworks:**
        """
        
        if not related_controls:
            analysis += "\nNo directly related controls found across other frameworks."
        else:
            for control in related_controls:
                analysis += f"""
### {control.framework.value} - {control.name}
- **Control ID:** {control.id}
- **Risk Level:** {control.risk_level.value}
- **Description:** {control.description}
- **Key Overlaps:** Similar requirements around control objectives and evidence types
                """
        
        analysis += f"""

**Compliance Optimization Opportunities:**
- Leverage common evidence across related controls
- Align testing procedures to cover multiple frameworks
- Standardize documentation and reporting processes
- Coordinate remediation efforts for maximum efficiency
        """
        
        return analysis.strip()


class SimulationAgent(ComplianceAgent):
    """Agent that performs what-if analysis and change impact simulation"""
    
    def __init__(self):
        super().__init__(
            "Simulation Agent",
            "Performs what-if scenario analysis and predicts compliance impact of changes"
        )
    
    def analyze(self, context: Dict[str, Any]) -> AgentResponse:
        """Simulate impact of proposed changes"""
        changes = context.get("changes", {})
        if not changes:
            return AgentResponse(
                content="No changes provided for simulation",
                sources=[],
                confidence=0.0,
                reasoning="Missing required changes parameter"
            )
        
        # Perform impact simulation using knowledge graph
        impact = knowledge_graph.simulate_change_impact(changes)
        
        # Generate simulation report
        simulation_report = self._generate_simulation_report(changes, impact)
        
        # Sources are the changed entities
        sources = list(changes.keys())
        
        return AgentResponse(
            content=simulation_report,
            sources=sources,
            confidence=0.70,
            reasoning="Simulation based on knowledge graph relationship analysis"
        )
    
    def _generate_simulation_report(self, changes: Dict[str, Any], 
                                  impact: Dict[str, List[str]]) -> str:
        """Generate simulation analysis report"""
        report = """
## Change Impact Simulation

**Proposed Changes:**
        """
        
        for entity_id, change in changes.items():
            report += f"\n- **{entity_id}:** {change}"
        
        report += f"""

**Predicted Impact Analysis:**

**Affected Entities:** {len(impact['affected_entities'])}
        """
        
        for entity_id in impact['affected_entities'][:5]:  # Show first 5
            entity_node = knowledge_graph.graph.nodes.get(entity_id)
            entity_name = entity_node.get('name', entity_id) if entity_node else entity_id
            report += f"\n- {entity_name} ({entity_id})"
        
        if len(impact['affected_entities']) > 5:
            report += f"\n- ... and {len(impact['affected_entities']) - 5} more entities"
        
        report += f"""

**Affected Controls:** {len(impact['affected_controls'])}
        """
        
        for control_id in impact['affected_controls'][:5]:  # Show first 5
            control = compliance_registry.controls.get(control_id)
            control_name = control.name if control else control_id
            report += f"\n- {control_name} ({control_id})"
        
        if len(impact['affected_controls']) > 5:
            report += f"\n- ... and {len(impact['affected_controls']) - 5} more controls"
        
        report += f"""

**Risk Assessment:**
- **Scope:** Changes will impact {len(impact['affected_entities'])} entities and {len(impact['affected_controls'])} controls
- **Recommendation:** Conduct detailed impact assessment before implementation
- **Monitoring:** Establish enhanced monitoring for affected compliance areas

**Next Steps:**
1. Review detailed impact on each affected entity
2. Update compliance documentation and procedures  
3. Notify relevant stakeholders of potential changes
4. Plan phased implementation if appropriate
        """
        
        return report.strip()


class AgentOrchestrator:
    """Orchestrates multiple agents for comprehensive compliance analysis"""
    
    def __init__(self):
        self.agents = {
            "findings": FindingsExplanationAgent(),
            "crosswalk": CrosswalkAgent(), 
            "simulation": SimulationAgent()
        }
    
    def get_agent(self, agent_type: str) -> Optional[ComplianceAgent]:
        """Get a specific agent by type"""
        return self.agents.get(agent_type)
    
    def analyze_finding(self, finding_id: str) -> AgentResponse:
        """Analyze a compliance finding"""
        return self.agents["findings"].analyze({"finding_id": finding_id})
    
    def crosswalk_control(self, control_id: str) -> AgentResponse:
        """Perform crosswalk analysis for a control"""
        return self.agents["crosswalk"].analyze({"control_id": control_id})
    
    def simulate_changes(self, changes: Dict[str, Any]) -> AgentResponse:
        """Simulate impact of changes"""
        return self.agents["simulation"].analyze({"changes": changes})


# Global agent orchestrator instance
agent_orchestrator = AgentOrchestrator()