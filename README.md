# SAUL - Compliance Audit Platform

A GraphRAG-powered platform for multinational corporate counsel/CROs to run dynamic, traceable compliance audits (SOX, FCPA, GDPR, CSRD, etc.) and risk scenarios.

## Overview

SAUL fuses corporate documents into a provenance-rich knowledge graph for tailored LLM agents that explain findings, cite sources, and simulate "what-if" scenarios. The platform crosswalks SOX/FCPA/GDPR/CSRD controls, obligations, and evidence across entities, systems, and geographies—then simulates change impacts.

## Key Features

### 🏗️ **GraphRAG Architecture**
- Knowledge graph for compliance relationships and provenance tracking
- Document ingestion and entity relationship mapping
- Cross-framework compliance control mapping

### 📋 **Compliance Framework Support**
- **SOX (Sarbanes-Oxley)** - Financial reporting and internal controls
- **FCPA (Foreign Corrupt Practices Act)** - Anti-bribery and books & records  
- **GDPR (General Data Protection Regulation)** - Data protection and privacy
- **CSRD (Corporate Sustainability Reporting Directive)** - ESG reporting

### 🤖 **AI-Powered Analysis**
- **Findings Explanation Agent** - Explains audit findings with context and recommendations
- **Crosswalk Agent** - Maps relationships between compliance frameworks
- **Simulation Agent** - Performs "what-if" analysis and change impact assessment

### 🔄 **Document Processing**
- Automated document analysis and compliance framework identification
- Entity extraction and relationship mapping
- Evidence linking and source citation

### 🌍 **Multi-Geography Support**
- Geography-aware control and obligation mapping
- Cross-border compliance requirement analysis
- Entity hierarchy across jurisdictions

## Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/E28M5/SAUL.git
cd SAUL
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Run the application**
```bash
python main.py
```

5. **Access the platform**
- Web Interface: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Running Tests
```bash
python -m pytest tests/ -v
```

## Architecture

### Core Components

```
saul/
├── api/                    # FastAPI web application
├── agents/                 # AI agents for analysis
├── compliance/             # Framework definitions
├── core/                   # Application configuration
├── frontend/               # Web interface
├── knowledge_graph/        # Graph database service
├── models/                 # Data models
└── services/               # Business logic services
```

### Technology Stack
- **Backend**: FastAPI, Python
- **Knowledge Graph**: NetworkX (extensible to Neo4j)
- **AI/LLM**: Structured agents with configurable backends
- **Frontend**: HTML/CSS/JavaScript
- **Testing**: pytest

## API Endpoints

### Compliance Frameworks
```
GET  /api/frameworks                    # List all frameworks
GET  /api/frameworks/{framework}/controls    # Get framework controls
GET  /api/frameworks/{framework}/obligations # Get framework obligations
```

### Document Management
```
POST /api/documents/upload              # Upload and process documents
GET  /api/documents                     # List all documents
GET  /api/documents/statistics          # Get processing stats
```

### Entity Management
```
POST /api/entities                      # Create entity
GET  /api/entities                      # List entities
GET  /api/entities/{id}/relationships   # Get entity relationships
```

### Audit Findings
```
POST /api/findings                      # Create finding
GET  /api/findings                      # List findings
GET  /api/findings/{id}/analysis        # Get AI analysis
```

### Analysis & Simulation
```
POST /api/controls/{id}/crosswalk       # Framework crosswalk analysis
POST /api/simulations                   # Run what-if simulation
GET  /api/knowledge-graph/statistics    # Graph statistics
```

## Usage Examples

### 1. Upload a Compliance Document
```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "GDPR Privacy Policy 2024",
    "document_type": "policy",
    "source": "Legal Department",
    "content": "This policy outlines data protection requirements..."
  }'
```

### 2. Create an Entity
```bash
curl -X POST "http://localhost:8000/api/entities" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "European Operations",
    "type": "subsidiary",
    "geography": "EU"
  }'
```

### 3. Run Framework Crosswalk Analysis
```bash
curl -X POST "http://localhost:8000/api/controls/SOX_302/crosswalk"
```

### 4. Simulate Change Impact
```bash
curl -X POST "http://localhost:8000/api/simulations" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "EU Subsidiary Restructure",
    "description": "Impact of restructuring European operations",
    "changes": {
      "entity_european_ops": "merge with APAC division"
    }
  }'
```

## Web Interface Features

The web interface provides:

1. **Dashboard** - Overview of frameworks, statistics, and platform status
2. **Document Processing** - Upload and analyze compliance documents
3. **Entity Management** - Create and manage organizational entities
4. **Audit Findings** - Record and analyze compliance findings
5. **What-If Simulation** - Model change impacts across the organization
6. **Framework Crosswalk** - Analyze relationships between compliance frameworks

## Compliance Framework Details

### SOX (Sarbanes-Oxley Act)
- **SOX 302**: Management Assessment of Internal Controls
- **SOX 404**: Internal Controls Over Financial Reporting
- **SOX 409**: Real-time Disclosure Requirements

### FCPA (Foreign Corrupt Practices Act)
- **Anti-Bribery Controls**: Prevention of foreign official bribery
- **Books & Records**: Accurate financial documentation
- **Third Party Risk**: Due diligence and monitoring

### GDPR (General Data Protection Regulation)
- **Consent Management**: Valid consent collection and management
- **Data Subject Rights**: Access, rectification, erasure, portability
- **Breach Notification**: 72-hour notification requirements
- **Data Protection Officer**: DPO appointment and responsibilities

### CSRD (Corporate Sustainability Reporting Directive)
- **Double Materiality**: Impact and financial materiality assessment
- **Sustainability Reporting**: ESRS-compliant reporting
- **External Assurance**: Independent verification requirements

## Development

### Project Structure
```
SAUL/
├── saul/                  # Main package
│   ├── api/              # Web API
│   ├── agents/           # AI agents
│   ├── compliance/       # Framework definitions
│   ├── core/             # Configuration
│   ├── frontend/         # Web interface
│   ├── knowledge_graph/  # Graph service
│   ├── models/           # Data models
│   └── services/         # Business logic
├── tests/                # Test suite
├── requirements.txt      # Dependencies
├── main.py              # Application entry point
└── README.md            # This file
```

### Adding New Compliance Frameworks

1. **Create framework definition**
```python
# saul/compliance/new_framework.py
from ..models.compliance import ComplianceControl, ComplianceFramework

NEW_FRAMEWORK_CONTROLS = {
    "CONTROL_ID": ComplianceControl(
        id="CONTROL_ID",
        framework=ComplianceFramework.NEW,
        name="Control Name",
        description="Control description",
        requirements=["Requirement 1"],
        evidence_types=["Evidence type"],
        risk_level=RiskLevel.MEDIUM
    )
}
```

2. **Register in framework registry**
```python
# saul/compliance/registry.py
from .new_framework import NEW_FRAMEWORK_CONTROLS

# Add to _load_frameworks method
self.controls.update(NEW_FRAMEWORK_CONTROLS)
```

### Extending AI Agents

Create new agents by extending the `ComplianceAgent` base class:

```python
class MyCustomAgent(ComplianceAgent):
    def __init__(self):
        super().__init__("My Agent", "Agent description")
    
    def analyze(self, context: Dict[str, Any]) -> AgentResponse:
        # Implement analysis logic
        return AgentResponse(
            content="Analysis result",
            sources=["source1"],
            confidence=0.85,
            reasoning="Analysis reasoning"
        )
```

## Configuration

Key configuration options in `.env`:

```bash
# Database (for future persistence)
DATABASE_URL=postgresql://user:pass@localhost:5432/saul

# Neo4j (for advanced graph features)
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# OpenAI (for advanced LLM features)
OPENAI_API_KEY=your_api_key_here

# Application
DEBUG=True
SECRET_KEY=your_secret_key
```

## Roadmap

### Phase 1 (Current) ✅
- [x] Core compliance framework definitions
- [x] Knowledge graph infrastructure
- [x] Basic AI agents for analysis
- [x] Document processing pipeline
- [x] REST API and web interface
- [x] Framework crosswalk capabilities

### Phase 2 (Planned)
- [ ] Advanced LLM integration (OpenAI, Anthropic)
- [ ] Vector embeddings for semantic search
- [ ] Advanced document parsing (PDF, Word)
- [ ] Real-time collaboration features
- [ ] Enhanced visualization and reporting

### Phase 3 (Future)
- [ ] Neo4j integration for large-scale graphs
- [ ] Machine learning for risk prediction
- [ ] Integration with compliance tools
- [ ] Advanced workflow automation
- [ ] Mobile application

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the GitHub repository
- Check the API documentation at `/docs`
- Review the test suite for usage examples

---

**SAUL** - Empowering compliance professionals with AI-driven insights and comprehensive risk management.
