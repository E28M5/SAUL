"""
Main entry point for SAUL application
"""
import uvicorn
from saul.api.main import app


if __name__ == "__main__":
    print("Starting SAUL - Compliance Audit Platform")
    print("GraphRAG-powered platform for multinational corporate counsel/CROs")
    print("")
    print("Access the application at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")
    print("")
    
    uvicorn.run(
        app,
        host="0.0.0.0", 
        port=8000,
        log_level="info",
        reload=True
    )