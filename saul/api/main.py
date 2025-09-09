"""
FastAPI Application for SAUL
Main API endpoints for the compliance audit platform
"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import uvicorn

from ..models.compliance import (
    ComplianceFramework, Entity, Document, ComplianceControl, 
    AuditFinding, SimulationScenario, RiskLevel
)
from ..compliance.registry import compliance_registry
from ..knowledge_graph.service import knowledge_graph
from ..agents.service import agent_orchestrator
from ..services.document_processing import document_processor


# Request/Response Models
class DocumentUploadRequest(BaseModel):
    title: str
    document_type: str
    source: str
    content: str


class EntityCreateRequest(BaseModel):
    name: str
    type: str
    geography: str
    parent_id: Optional[str] = None
    metadata: Dict[str, Any] = {}


class FindingCreateRequest(BaseModel):
    control_id: str
    entity_id: str
    description: str
    risk_level: str
    evidence: List[str] = []
    recommendations: List[str] = []


class SimulationRequest(BaseModel):
    name: str
    description: str
    changes: Dict[str, Any]


class CrosswalkRequest(BaseModel):
    control_id: str


# Initialize FastAPI app
app = FastAPI(
    title="SAUL - Compliance Audit Platform",
    description="GraphRAG-powered platform for multinational corporate counsel/CROs",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "SAUL"}


# Compliance Framework Endpoints
@app.get("/api/frameworks")
async def get_frameworks():
    """Get all supported compliance frameworks"""
    frameworks = compliance_registry.get_all_frameworks()
    return {"frameworks": [fw.value for fw in frameworks]}


@app.get("/api/frameworks/{framework}/controls")
async def get_framework_controls(framework: str):
    """Get all controls for a specific framework"""
    try:
        fw = ComplianceFramework(framework)
        controls = compliance_registry.get_controls_by_framework(fw)
        return {"framework": framework, "controls": controls}
    except ValueError:
        raise HTTPException(status_code=404, detail=f"Framework {framework} not found")


@app.get("/api/frameworks/{framework}/obligations")
async def get_framework_obligations(framework: str):
    """Get all obligations for a specific framework"""
    try:
        fw = ComplianceFramework(framework)
        obligations = compliance_registry.get_obligations_by_framework(fw)
        return {"framework": framework, "obligations": obligations}
    except ValueError:
        raise HTTPException(status_code=404, detail=f"Framework {framework} not found")


# Controls Endpoints
@app.get("/api/controls")
async def get_all_controls():
    """Get all compliance controls"""
    return {"controls": compliance_registry.controls}


@app.get("/api/controls/{control_id}")
async def get_control(control_id: str):
    """Get specific control details"""
    control = compliance_registry.controls.get(control_id)
    if not control:
        raise HTTPException(status_code=404, detail=f"Control {control_id} not found")
    return {"control": control}


@app.post("/api/controls/{control_id}/crosswalk")
async def crosswalk_control(control_id: str):
    """Get crosswalk analysis for a control"""
    if control_id not in compliance_registry.controls:
        raise HTTPException(status_code=404, detail=f"Control {control_id} not found")
    
    response = agent_orchestrator.crosswalk_control(control_id)
    return {
        "control_id": control_id,
        "crosswalk_analysis": response.content,
        "related_controls": response.sources,
        "confidence": response.confidence
    }


# Document Management Endpoints
@app.post("/api/documents/upload")
async def upload_document(request: DocumentUploadRequest):
    """Upload and process a document"""
    metadata = {
        "title": request.title,
        "document_type": request.document_type,
        "source": request.source
    }
    
    result = document_processor.process_document(request.content, metadata)
    
    if result.success:
        return {
            "success": True,
            "document_id": result.document_id,
            "extracted_entities": result.extracted_entities,
            "identified_frameworks": [fw.value for fw in result.identified_frameworks],
            "confidence_score": result.confidence_score
        }
    else:
        raise HTTPException(status_code=400, detail=result.error_message)


@app.get("/api/documents")
async def get_documents():
    """Get all documents in the knowledge graph"""
    documents = []
    for node_id, data in knowledge_graph.graph.nodes(data=True):
        if data.get("type") == "document":
            documents.append({
                "id": node_id,
                "title": data.get("title"),
                "document_type": data.get("document_type"),
                "source": data.get("source"),
                "created_at": data.get("created_at")
            })
    return {"documents": documents}


@app.get("/api/documents/statistics")
async def get_document_statistics():
    """Get document processing statistics"""
    stats = document_processor.get_processing_statistics()
    return stats


# Entity Management Endpoints
@app.post("/api/entities")
async def create_entity(request: EntityCreateRequest):
    """Create a new entity"""
    from ..models.compliance import EntityType
    
    try:
        entity_type = EntityType(request.type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {request.type}")
    
    entity = Entity(
        id=f"entity_{request.name.lower().replace(' ', '_')}",
        name=request.name,
        type=entity_type,
        geography=request.geography,
        parent_id=request.parent_id,
        metadata=request.metadata
    )
    
    if knowledge_graph.add_entity(entity):
        return {"success": True, "entity_id": entity.id}
    else:
        raise HTTPException(status_code=400, detail="Failed to create entity")


@app.get("/api/entities")
async def get_entities():
    """Get all entities"""
    entities = []
    for node_id, data in knowledge_graph.graph.nodes(data=True):
        if data.get("type") == "entity":
            entities.append({
                "id": node_id,
                "name": data.get("name"),
                "entity_type": data.get("entity_type"),
                "geography": data.get("geography"),
                "metadata": data.get("metadata", {})
            })
    return {"entities": entities}


@app.get("/api/entities/{entity_id}/relationships")
async def get_entity_relationships(entity_id: str):
    """Get relationships for an entity"""
    relationships = knowledge_graph.get_entity_relationships(entity_id)
    return {"entity_id": entity_id, "relationships": relationships}


# Findings Management Endpoints
@app.post("/api/findings")
async def create_finding(request: FindingCreateRequest):
    """Create a new audit finding"""
    from datetime import datetime
    
    try:
        risk_level = RiskLevel(request.risk_level)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid risk level: {request.risk_level}")
    
    finding = AuditFinding(
        id=f"finding_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        control_id=request.control_id,
        entity_id=request.entity_id,
        description=request.description,
        risk_level=risk_level,
        evidence=request.evidence,
        recommendations=request.recommendations,
        created_at=datetime.now()
    )
    
    if knowledge_graph.add_finding(finding):
        return {"success": True, "finding_id": finding.id}
    else:
        raise HTTPException(status_code=400, detail="Failed to create finding")


@app.get("/api/findings")
async def get_findings():
    """Get all audit findings"""
    findings = []
    for node_id, data in knowledge_graph.graph.nodes(data=True):
        if data.get("type") == "finding":
            findings.append({
                "id": node_id,
                "control_id": data.get("control_id"),
                "entity_id": data.get("entity_id"),
                "description": data.get("description"),
                "risk_level": data.get("risk_level"),
                "status": data.get("status"),
                "created_at": data.get("created_at")
            })
    return {"findings": findings}


@app.get("/api/findings/{finding_id}/analysis")
async def analyze_finding(finding_id: str):
    """Get AI analysis of a finding"""
    # Check if finding exists
    if not knowledge_graph.graph.has_node(finding_id):
        raise HTTPException(status_code=404, detail=f"Finding {finding_id} not found")
    
    response = agent_orchestrator.analyze_finding(finding_id)
    return {
        "finding_id": finding_id,
        "analysis": response.content,
        "sources": response.sources,
        "confidence": response.confidence,
        "reasoning": response.reasoning
    }


# Simulation Endpoints
@app.post("/api/simulations")
async def run_simulation(request: SimulationRequest):
    """Run a what-if simulation"""
    response = agent_orchestrator.simulate_changes(request.changes)
    
    return {
        "simulation_name": request.name,
        "description": request.description,
        "changes": request.changes,
        "analysis": response.content,
        "affected_sources": response.sources,
        "confidence": response.confidence
    }


# Knowledge Graph Endpoints
@app.get("/api/knowledge-graph/statistics")
async def get_knowledge_graph_stats():
    """Get knowledge graph statistics"""
    stats = knowledge_graph.get_graph_statistics()
    return stats


@app.get("/api/knowledge-graph/path/{source_id}/{target_id}")
async def find_compliance_path(source_id: str, target_id: str):
    """Find compliance path between two entities"""
    path = knowledge_graph.find_compliance_path(source_id, target_id)
    return {
        "source_id": source_id,
        "target_id": target_id,
        "path": path,
        "path_length": len(path) - 1 if path else -1
    }


# Geography-based Endpoints
@app.get("/api/geography/{geography}/controls")
async def get_geography_controls(geography: str):
    """Get controls applicable to a specific geography"""
    controls = compliance_registry.get_controls_by_geography(geography)
    return {"geography": geography, "controls": controls}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)