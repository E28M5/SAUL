"""
Basic tests for SAUL compliance platform
"""
import pytest
from datetime import datetime
from saul.models.compliance import (
    ComplianceFramework, Entity, EntityType, RiskLevel,
    ComplianceControl, AuditFinding
)
from saul.compliance.registry import compliance_registry
from saul.knowledge_graph.service import KnowledgeGraphService
from saul.agents.service import AgentOrchestrator
from saul.services.document_processing import DocumentProcessingService


class TestComplianceModels:
    """Test compliance model definitions"""
    
    def test_compliance_framework_enum(self):
        """Test compliance framework enumeration"""
        assert ComplianceFramework.SOX == "sox"
        assert ComplianceFramework.FCPA == "fcpa"
        assert ComplianceFramework.GDPR == "gdpr"
        assert ComplianceFramework.CSRD == "csrd"
    
    def test_entity_creation(self):
        """Test entity model creation"""
        entity = Entity(
            id="test_entity",
            name="Test Entity",
            type=EntityType.SUBSIDIARY,
            geography="US"
        )
        
        assert entity.id == "test_entity"
        assert entity.name == "Test Entity"
        assert entity.type == EntityType.SUBSIDIARY
        assert entity.geography == "US"
    
    def test_audit_finding_creation(self):
        """Test audit finding model creation"""
        finding = AuditFinding(
            id="test_finding",
            control_id="SOX_302",
            entity_id="test_entity",
            description="Test finding description",
            risk_level=RiskLevel.HIGH,
            evidence=["doc1", "doc2"],
            recommendations=["Fix issue", "Implement control"],
            created_at=datetime.now()
        )
        
        assert finding.control_id == "SOX_302"
        assert finding.risk_level == RiskLevel.HIGH
        assert len(finding.evidence) == 2


class TestComplianceRegistry:
    """Test compliance registry functionality"""
    
    def test_framework_loading(self):
        """Test that all frameworks are loaded"""
        assert len(compliance_registry.controls) > 0
        assert len(compliance_registry.obligations) > 0
    
    def test_get_controls_by_framework(self):
        """Test getting controls by framework"""
        sox_controls = compliance_registry.get_controls_by_framework(ComplianceFramework.SOX)
        assert len(sox_controls) > 0
        
        for control in sox_controls.values():
            assert control.framework == ComplianceFramework.SOX
    
    def test_crosswalk_functionality(self):
        """Test basic crosswalk functionality"""
        related = compliance_registry.crosswalk_controls("SOX_302")
        # Should return a list (may be empty for simple keyword matching)
        assert isinstance(related, list)


class TestKnowledgeGraph:
    """Test knowledge graph functionality"""
    
    def setup_method(self):
        """Set up test knowledge graph"""
        self.kg = KnowledgeGraphService()
    
    def test_add_entity(self):
        """Test adding entity to knowledge graph"""
        entity = Entity(
            id="test_entity_kg",
            name="Test KG Entity",
            type=EntityType.DEPARTMENT,
            geography="EU"
        )
        
        result = self.kg.add_entity(entity)
        assert result is True
        assert self.kg.graph.has_node("test_entity_kg")
    
    def test_add_control(self):
        """Test adding control to knowledge graph"""
        control = ComplianceControl(
            id="TEST_CONTROL",
            framework=ComplianceFramework.GDPR,
            name="Test Control",
            description="Test control description",
            requirements=["Requirement 1"],
            evidence_types=["Evidence 1"],
            risk_level=RiskLevel.MEDIUM
        )
        
        result = self.kg.add_control(control)
        assert result is True
        assert self.kg.graph.has_node("TEST_CONTROL")
    
    def test_graph_statistics(self):
        """Test graph statistics functionality"""
        stats = self.kg.get_graph_statistics()
        assert "total_nodes" in stats
        assert "total_edges" in stats
        assert "node_types" in stats


class TestAgentOrchestrator:
    """Test AI agent functionality"""
    
    def setup_method(self):
        """Set up test environment"""
        self.orchestrator = AgentOrchestrator()
        
        # Add test data to knowledge graph
        from saul.knowledge_graph.service import knowledge_graph
        
        # Add a test finding
        finding = AuditFinding(
            id="test_finding_agent",
            control_id="SOX_302",
            entity_id="test_entity_agent",
            description="Test finding for agent analysis",
            risk_level=RiskLevel.HIGH,
            evidence=["test_doc"],
            recommendations=["Test recommendation"],
            created_at=datetime.now()
        )
        knowledge_graph.add_finding(finding)
    
    def test_crosswalk_agent(self):
        """Test crosswalk agent functionality"""
        response = self.orchestrator.crosswalk_control("SOX_302")
        
        assert response.content is not None
        assert len(response.content) > 0
        assert response.confidence > 0
    
    def test_simulation_agent(self):
        """Test simulation agent functionality"""
        changes = {"test_entity": "restructure department"}
        response = self.orchestrator.simulate_changes(changes)
        
        assert response.content is not None
        assert len(response.content) > 0
        assert response.confidence > 0


class TestDocumentProcessor:
    """Test document processing functionality"""
    
    def setup_method(self):
        """Set up test environment"""
        self.processor = DocumentProcessingService()
    
    def test_policy_document_processing(self):
        """Test processing of policy documents"""
        content = """
        This is a sample GDPR privacy policy document.
        It contains information about data protection and consent management.
        The policy applies to our European subsidiary operations.
        """
        
        metadata = {
            "title": "GDPR Privacy Policy",
            "document_type": "policy",
            "source": "Legal Department"
        }
        
        result = self.processor.process_document(content, metadata)
        
        assert result.success is True
        assert result.document_id is not None
        assert ComplianceFramework.GDPR in result.identified_frameworks
        assert result.confidence_score > 0
    
    def test_audit_report_processing(self):
        """Test processing of audit reports"""
        content = """
        Internal Audit Report - SOX Compliance Assessment
        
        Finding: Deficiency in management assessment procedures
        
        The audit identified a gap in the SOX 404 control testing process
        for the finance system in our US operations.
        """
        
        metadata = {
            "title": "SOX Audit Report",
            "document_type": "audit_report", 
            "source": "Internal Audit"
        }
        
        result = self.processor.process_document(content, metadata)
        
        assert result.success is True
        assert result.document_id is not None
        assert ComplianceFramework.SOX in result.identified_frameworks


if __name__ == "__main__":
    pytest.main([__file__, "-v"])