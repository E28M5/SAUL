"""
Knowledge Graph Service for SAUL
Manages the graph database storing compliance relationships, entities, and documents
"""
from typing import List, Dict, Optional, Any
import networkx as nx
from dataclasses import dataclass
from ..models.compliance import Entity, Document, ComplianceControl, AuditFinding, EntityType


@dataclass
class GraphNode:
    """A node in the knowledge graph"""
    id: str
    type: str  # entity, document, control, finding, etc.
    properties: Dict[str, Any]


@dataclass
class GraphRelationship:
    """A relationship in the knowledge graph"""
    source_id: str
    target_id: str
    relationship_type: str
    properties: Dict[str, Any]


class KnowledgeGraphService:
    """Service for managing the knowledge graph"""
    
    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self._initialize_schema()
    
    def _initialize_schema(self):
        """Initialize the graph schema with node and relationship types"""
        self.node_types = {
            "entity", "document", "control", "obligation", 
            "finding", "framework", "geography"
        }
        self.relationship_types = {
            "BELONGS_TO", "APPLIES_TO", "REQUIRES", "EVIDENCES",
            "CONTROLS", "RELATES_TO", "LOCATED_IN", "DERIVED_FROM"
        }
    
    def add_entity(self, entity: Entity) -> bool:
        """Add an entity to the knowledge graph"""
        try:
            self.graph.add_node(
                entity.id,
                type="entity",
                entity_type=entity.type.value,
                name=entity.name,
                geography=entity.geography,
                metadata=entity.metadata
            )
            
            # Add geography relationship if not exists
            if not self.graph.has_node(entity.geography):
                self.graph.add_node(entity.geography, type="geography", name=entity.geography)
            
            self.graph.add_edge(entity.id, entity.geography, type="LOCATED_IN")
            
            # Add parent relationship if exists
            if entity.parent_id and self.graph.has_node(entity.parent_id):
                self.graph.add_edge(entity.id, entity.parent_id, type="BELONGS_TO")
            
            return True
        except Exception as e:
            print(f"Error adding entity {entity.id}: {e}")
            return False
    
    def add_document(self, document: Document) -> bool:
        """Add a document to the knowledge graph"""
        try:
            self.graph.add_node(
                document.id,
                type="document",
                title=document.title,
                document_type=document.document_type,
                source=document.source,
                created_at=document.created_at.isoformat(),
                updated_at=document.updated_at.isoformat()
            )
            
            # Link to entities
            for entity_id in document.entities:
                if self.graph.has_node(entity_id):
                    self.graph.add_edge(document.id, entity_id, type="RELATES_TO")
            
            # Link to frameworks
            for framework in document.frameworks:
                framework_id = f"framework_{framework.value}"
                if not self.graph.has_node(framework_id):
                    self.graph.add_node(framework_id, type="framework", name=framework.value)
                self.graph.add_edge(document.id, framework_id, type="APPLIES_TO")
            
            return True
        except Exception as e:
            print(f"Error adding document {document.id}: {e}")
            return False
    
    def add_control(self, control: ComplianceControl) -> bool:
        """Add a compliance control to the knowledge graph"""
        try:
            self.graph.add_node(
                control.id,
                type="control",
                framework=control.framework.value,
                name=control.name,
                description=control.description,
                risk_level=control.risk_level.value,
                requirements=control.requirements,
                evidence_types=control.evidence_types
            )
            
            # Link to framework
            framework_id = f"framework_{control.framework.value}"
            if not self.graph.has_node(framework_id):
                self.graph.add_node(framework_id, type="framework", name=control.framework.value)
            self.graph.add_edge(control.id, framework_id, type="BELONGS_TO")
            
            # Link to applicable entities
            for entity_id in control.applicable_entities:
                if self.graph.has_node(entity_id):
                    self.graph.add_edge(control.id, entity_id, type="APPLIES_TO")
            
            return True
        except Exception as e:
            print(f"Error adding control {control.id}: {e}")
            return False
    
    def add_finding(self, finding: AuditFinding) -> bool:
        """Add an audit finding to the knowledge graph"""
        try:
            self.graph.add_node(
                finding.id,
                type="finding",
                control_id=finding.control_id,
                entity_id=finding.entity_id,
                description=finding.description,
                risk_level=finding.risk_level.value,
                recommendations=finding.recommendations,
                status=finding.status,
                created_at=finding.created_at.isoformat()
            )
            
            # Link to control and entity
            if self.graph.has_node(finding.control_id):
                self.graph.add_edge(finding.id, finding.control_id, type="RELATES_TO")
            if self.graph.has_node(finding.entity_id):
                self.graph.add_edge(finding.id, finding.entity_id, type="RELATES_TO")
            
            # Link to evidence documents
            for evidence_id in finding.evidence:
                if self.graph.has_node(evidence_id):
                    self.graph.add_edge(finding.id, evidence_id, type="EVIDENCES")
            
            return True
        except Exception as e:
            print(f"Error adding finding {finding.id}: {e}")
            return False
    
    def get_entity_relationships(self, entity_id: str) -> Dict[str, List[str]]:
        """Get all relationships for an entity"""
        if not self.graph.has_node(entity_id):
            return {}
        
        relationships = {}
        
        # Outgoing relationships
        for target in self.graph.successors(entity_id):
            edge_data = self.graph.get_edge_data(entity_id, target)
            for edge in edge_data.values():
                rel_type = edge.get('type', 'UNKNOWN')
                if rel_type not in relationships:
                    relationships[rel_type] = []
                relationships[rel_type].append(target)
        
        # Incoming relationships  
        for source in self.graph.predecessors(entity_id):
            edge_data = self.graph.get_edge_data(source, entity_id)
            for edge in edge_data.values():
                rel_type = f"INVERSE_{edge.get('type', 'UNKNOWN')}"
                if rel_type not in relationships:
                    relationships[rel_type] = []
                relationships[rel_type].append(source)
        
        return relationships
    
    def find_compliance_path(self, entity_id: str, control_id: str) -> List[str]:
        """Find path from entity to control through compliance relationships"""
        if not (self.graph.has_node(entity_id) and self.graph.has_node(control_id)):
            return []
        
        try:
            return nx.shortest_path(self.graph, entity_id, control_id)
        except nx.NetworkXNoPath:
            return []
    
    def get_related_entities(self, entity_id: str, max_distance: int = 2) -> List[str]:
        """Get entities related within specified distance"""
        if not self.graph.has_node(entity_id):
            return []
        
        related = []
        try:
            # Get nodes within max_distance
            for node in nx.single_source_shortest_path_length(
                self.graph, entity_id, cutoff=max_distance
            ):
                if (node != entity_id and 
                    self.graph.nodes[node].get('type') == 'entity'):
                    related.append(node)
        except Exception:
            pass
        
        return related
    
    def simulate_change_impact(self, changes: Dict[str, Any]) -> Dict[str, List[str]]:
        """Simulate impact of changes on the compliance graph"""
        impact = {
            "affected_entities": [],
            "affected_controls": [],
            "affected_findings": []
        }
        
        # This is a simplified simulation - would be more sophisticated in practice
        for entity_id, change in changes.items():
            if self.graph.has_node(entity_id):
                # Get all related nodes
                related = list(self.graph.successors(entity_id)) + list(self.graph.predecessors(entity_id))
                
                for node_id in related:
                    node_type = self.graph.nodes[node_id].get('type')
                    if node_type == 'entity':
                        impact["affected_entities"].append(node_id)
                    elif node_type == 'control':
                        impact["affected_controls"].append(node_id)
                    elif node_type == 'finding':
                        impact["affected_findings"].append(node_id)
        
        # Remove duplicates
        for key in impact:
            impact[key] = list(set(impact[key]))
        
        return impact
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """Get statistics about the knowledge graph"""
        stats = {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "node_types": {},
            "relationship_types": {}
        }
        
        # Count by node type
        for node_id in self.graph.nodes():
            node_type = self.graph.nodes[node_id].get('type', 'unknown')
            stats["node_types"][node_type] = stats["node_types"].get(node_type, 0) + 1
        
        # Count by relationship type
        for edge in self.graph.edges(data=True):
            rel_type = edge[2].get('type', 'unknown')
            stats["relationship_types"][rel_type] = stats["relationship_types"].get(rel_type, 0) + 1
        
        return stats


# Global knowledge graph service instance
knowledge_graph = KnowledgeGraphService()