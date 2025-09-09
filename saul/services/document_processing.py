"""
Document Processing Service for SAUL
Handles document ingestion, analysis, and knowledge graph integration
"""
from typing import List, Dict, Optional, Any, Tuple
import hashlib
from datetime import datetime
from dataclasses import dataclass
from ..models.compliance import Document, ComplianceFramework, EntityType
from ..knowledge_graph.service import knowledge_graph
from ..compliance.registry import compliance_registry


@dataclass
class ProcessingResult:
    """Result of document processing"""
    success: bool
    document_id: Optional[str]
    extracted_entities: List[str]
    identified_frameworks: List[ComplianceFramework]
    confidence_score: float
    error_message: Optional[str] = None


class DocumentProcessor:
    """Base class for document processors"""
    
    def __init__(self, processor_type: str):
        self.processor_type = processor_type
    
    def can_process(self, document_type: str) -> bool:
        """Check if this processor can handle the document type"""
        raise NotImplementedError
    
    def process(self, content: str, metadata: Dict[str, Any]) -> ProcessingResult:
        """Process document content and extract compliance information"""
        raise NotImplementedError


class PolicyDocumentProcessor(DocumentProcessor):
    """Processor for corporate policy documents"""
    
    def __init__(self):
        super().__init__("policy")
        self.framework_keywords = {
            ComplianceFramework.SOX: [
                "sarbanes-oxley", "sox", "internal controls", "financial reporting",
                "ceo certification", "cfo certification", "audit committee"
            ],
            ComplianceFramework.FCPA: [
                "foreign corrupt practices", "fcpa", "anti-bribery", "anti-corruption",
                "foreign officials", "third party", "due diligence"
            ],
            ComplianceFramework.GDPR: [
                "gdpr", "data protection", "personal data", "consent", "data subject",
                "privacy", "data controller", "data processor"
            ],
            ComplianceFramework.CSRD: [
                "csrd", "sustainability", "esg", "materiality assessment",
                "environmental", "social", "governance", "esrs"
            ]
        }
    
    def can_process(self, document_type: str) -> bool:
        """Check if document is a policy document"""
        policy_types = ["policy", "procedure", "guideline", "standard", "manual"]
        return any(ptype in document_type.lower() for ptype in policy_types)
    
    def process(self, content: str, metadata: Dict[str, Any]) -> ProcessingResult:
        """Process policy document"""
        try:
            # Generate document ID
            doc_id = self._generate_document_id(content, metadata)
            
            # Extract entities mentioned in the document
            entities = self._extract_entities(content)
            
            # Identify applicable compliance frameworks
            frameworks = self._identify_frameworks(content)
            
            # Calculate confidence score
            confidence = self._calculate_confidence(content, entities, frameworks)
            
            # Create document object
            document = Document(
                id=doc_id,
                title=metadata.get("title", "Untitled Document"),
                content=content,
                document_type=metadata.get("document_type", "policy"),
                source=metadata.get("source", "unknown"),
                entities=entities,
                frameworks=frameworks,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            # Add to knowledge graph
            if knowledge_graph.add_document(document):
                return ProcessingResult(
                    success=True,
                    document_id=doc_id,
                    extracted_entities=entities,
                    identified_frameworks=frameworks,
                    confidence_score=confidence
                )
            else:
                return ProcessingResult(
                    success=False,
                    document_id=None,
                    extracted_entities=[],
                    identified_frameworks=[],
                    confidence_score=0.0,
                    error_message="Failed to add document to knowledge graph"
                )
                
        except Exception as e:
            return ProcessingResult(
                success=False,
                document_id=None,
                extracted_entities=[],
                identified_frameworks=[],
                confidence_score=0.0,
                error_message=f"Processing error: {str(e)}"
            )
    
    def _generate_document_id(self, content: str, metadata: Dict[str, Any]) -> str:
        """Generate unique document ID"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        title = metadata.get("title", "doc")
        safe_title = "".join(c for c in title if c.isalnum())[:20]
        return f"doc_{safe_title}_{content_hash}"
    
    def _extract_entities(self, content: str) -> List[str]:
        """Extract entity references from document content"""
        entities = []
        content_lower = content.lower()
        
        # Simple keyword-based entity extraction
        entity_keywords = {
            "subsidiary": ["subsidiary", "affiliate", "division", "business unit"],
            "department": ["department", "team", "group", "function"],
            "system": ["system", "application", "platform", "software"],
            "process": ["process", "procedure", "workflow", "operation"]
        }
        
        for entity_type, keywords in entity_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    # This is simplified - in practice would use NER
                    entities.append(f"entity_{entity_type}_{keyword}")
        
        return list(set(entities))  # Remove duplicates
    
    def _identify_frameworks(self, content: str) -> List[ComplianceFramework]:
        """Identify applicable compliance frameworks"""
        frameworks = []
        content_lower = content.lower()
        
        for framework, keywords in self.framework_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                frameworks.append(framework)
        
        return frameworks
    
    def _calculate_confidence(self, content: str, entities: List[str], 
                            frameworks: List[ComplianceFramework]) -> float:
        """Calculate confidence score for the processing"""
        base_score = 0.5
        
        # Boost for entity detection
        if entities:
            base_score += min(0.2, len(entities) * 0.05)
        
        # Boost for framework identification
        if frameworks:
            base_score += min(0.2, len(frameworks) * 0.1)
        
        # Boost for content length (more content = higher confidence)
        if len(content) > 1000:
            base_score += 0.1
        
        return min(1.0, base_score)


class AuditReportProcessor(DocumentProcessor):
    """Processor for audit reports and assessment documents"""
    
    def __init__(self):
        super().__init__("audit_report")
        self.finding_keywords = [
            "finding", "exception", "deficiency", "gap", "non-compliance",
            "weakness", "issue", "observation", "recommendation"
        ]
    
    def can_process(self, document_type: str) -> bool:
        """Check if document is an audit report"""
        audit_types = ["audit", "assessment", "review", "report", "evaluation"]
        return any(atype in document_type.lower() for atype in audit_types)
    
    def process(self, content: str, metadata: Dict[str, Any]) -> ProcessingResult:
        """Process audit report document"""
        try:
            # Generate document ID
            doc_id = self._generate_document_id(content, metadata)
            
            # Extract findings and entities
            findings = self._extract_findings(content)
            entities = self._extract_entities(content)
            
            # Identify frameworks
            frameworks = self._identify_frameworks(content)
            
            # Calculate confidence
            confidence = self._calculate_confidence(content, findings, frameworks)
            
            # Create document object
            document = Document(
                id=doc_id,
                title=metadata.get("title", "Untitled Audit Report"),
                content=content,
                document_type=metadata.get("document_type", "audit_report"),
                source=metadata.get("source", "unknown"),
                entities=entities,
                frameworks=frameworks,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            # Add to knowledge graph
            if knowledge_graph.add_document(document):
                return ProcessingResult(
                    success=True,
                    document_id=doc_id,
                    extracted_entities=entities,
                    identified_frameworks=frameworks,
                    confidence_score=confidence
                )
            else:
                return ProcessingResult(
                    success=False,
                    document_id=None,
                    extracted_entities=[],
                    identified_frameworks=[],
                    confidence_score=0.0,
                    error_message="Failed to add document to knowledge graph"
                )
                
        except Exception as e:
            return ProcessingResult(
                success=False,
                document_id=None,
                extracted_entities=[],
                identified_frameworks=[],
                confidence_score=0.0,
                error_message=f"Processing error: {str(e)}"
            )
    
    def _generate_document_id(self, content: str, metadata: Dict[str, Any]) -> str:
        """Generate unique document ID"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        title = metadata.get("title", "audit")
        safe_title = "".join(c for c in title if c.isalnum())[:20]
        return f"audit_{safe_title}_{content_hash}"
    
    def _extract_findings(self, content: str) -> List[str]:
        """Extract audit findings from content"""
        findings = []
        content_lower = content.lower()
        
        # Simple finding extraction based on keywords
        for keyword in self.finding_keywords:
            if keyword in content_lower:
                findings.append(f"finding_{keyword}")
        
        return findings
    
    def _extract_entities(self, content: str) -> List[str]:
        """Extract entity references from audit report"""
        # Reuse logic from PolicyDocumentProcessor
        entities = []
        content_lower = content.lower()
        
        entity_keywords = {
            "subsidiary": ["subsidiary", "affiliate", "division", "business unit"],
            "department": ["department", "team", "group", "function"],
            "system": ["system", "application", "platform", "software"],
            "process": ["process", "procedure", "workflow", "operation"]
        }
        
        for entity_type, keywords in entity_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    entities.append(f"entity_{entity_type}_{keyword}")
        
        return list(set(entities))
    
    def _identify_frameworks(self, content: str) -> List[ComplianceFramework]:
        """Identify compliance frameworks mentioned in audit report"""
        frameworks = []
        content_lower = content.lower()
        
        framework_keywords = {
            ComplianceFramework.SOX: ["sox", "sarbanes-oxley", "internal controls"],
            ComplianceFramework.FCPA: ["fcpa", "anti-bribery", "corruption"],
            ComplianceFramework.GDPR: ["gdpr", "data protection", "privacy"],
            ComplianceFramework.CSRD: ["csrd", "sustainability", "esg"]
        }
        
        for framework, keywords in framework_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                frameworks.append(framework)
        
        return frameworks
    
    def _calculate_confidence(self, content: str, findings: List[str], 
                            frameworks: List[ComplianceFramework]) -> float:
        """Calculate confidence score"""
        base_score = 0.6  # Higher base for audit reports
        
        if findings:
            base_score += min(0.2, len(findings) * 0.1)
        
        if frameworks:
            base_score += min(0.2, len(frameworks) * 0.1)
        
        if len(content) > 500:
            base_score += 0.1
        
        return min(1.0, base_score)


class DocumentProcessingService:
    """Main service for document processing and analysis"""
    
    def __init__(self):
        self.processors = [
            PolicyDocumentProcessor(),
            AuditReportProcessor()
        ]
    
    def process_document(self, content: str, metadata: Dict[str, Any]) -> ProcessingResult:
        """Process a document with appropriate processor"""
        document_type = metadata.get("document_type", "unknown")
        
        # Find appropriate processor
        processor = None
        for proc in self.processors:
            if proc.can_process(document_type):
                processor = proc
                break
        
        if not processor:
            # Use policy processor as default
            processor = self.processors[0]
        
        return processor.process(content, metadata)
    
    def batch_process_documents(self, documents: List[Tuple[str, Dict[str, Any]]]) -> List[ProcessingResult]:
        """Process multiple documents in batch"""
        results = []
        for content, metadata in documents:
            result = self.process_document(content, metadata)
            results.append(result)
        return results
    
    def get_processing_statistics(self) -> Dict[str, Any]:
        """Get statistics about processed documents"""
        # This would typically query a database
        stats = knowledge_graph.get_graph_statistics()
        
        return {
            "total_documents": stats["node_types"].get("document", 0),
            "frameworks_covered": len([fw for fw in ComplianceFramework]),
            "entities_identified": stats["node_types"].get("entity", 0),
            "processing_confidence": "85%"  # Would be calculated from actual data
        }


# Global document processing service instance
document_processor = DocumentProcessingService()