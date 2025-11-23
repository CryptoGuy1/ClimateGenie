"""
ClimateGenie API
FastAPI backend for exposing agent capabilities
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from loguru import logger
import sys

# Configure logging
logger.remove()
logger.add(sys.stdout, level="INFO")

from config.settings import get_settings
from src.agents.core_agents import AgentOrchestrator
from src.database.vector_store import VectorStore
from src.processing.document_processor import DocumentLoader

# Initialize FastAPI app
app = FastAPI(
    title="ClimateGenie API",
    description="AI-Powered Climate Adaptation Intelligence for Developing Nations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Get settings
settings = get_settings()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents and services
orchestrator = AgentOrchestrator()
vector_store = VectorStore()
doc_loader = DocumentLoader()


# Request/Response Models
class ChatRequest(BaseModel):
    """Request model for Q&A chat"""
    question: str = Field(..., description="User's question about climate adaptation")
    language: str = Field("en", description="Response language code")
    n_contexts: int = Field(5, ge=1, le=10, description="Number of context documents to retrieve")


class ChatResponse(BaseModel):
    """Response model for Q&A chat"""
    question: str
    answer: str
    sources: List[Dict[str, Any]]
    confidence: str
    language: str


class AdaptationPlanRequest(BaseModel):
    """Request model for adaptation planning"""
    location: str = Field(..., description="Geographic location")
    vulnerabilities: List[str] = Field(..., description="List of climate vulnerabilities")
    sector: str = Field(..., description="Primary sector (agriculture, water, etc.)")
    resources: str = Field("limited", description="Resource level (limited, moderate, substantial)")
    time_horizon: str = Field("5 years", description="Planning timeframe")
    language: str = Field("en", description="Output language")


class AdaptationPlanResponse(BaseModel):
    """Response model for adaptation planning"""
    location: str
    sector: str
    vulnerabilities: List[str]
    plan: str
    sources: List[Dict[str, Any]]
    language: str


class FundingRequest(BaseModel):
    """Request model for funding matching"""
    project_description: str = Field(..., description="Description of the adaptation project")
    location: str = Field(..., description="Project location")
    sector: str = Field(..., description="Primary sector")
    budget_range: str = Field("unknown", description="Estimated budget needs")
    language: str = Field("en", description="Output language")


class FundingResponse(BaseModel):
    """Response model for funding matching"""
    project_description: str
    location: str
    sector: str
    funding_analysis: str
    sources: List[Dict[str, Any]]
    language: str


class TranslationRequest(BaseModel):
    """Request model for translation"""
    text: str = Field(..., description="Text to translate")
    source_language: str = Field(..., description="Source language code")
    target_language: str = Field(..., description="Target language code")
    technical_level: str = Field("general", description="Technical level (general, intermediate, expert)")


class TranslationResponse(BaseModel):
    """Response model for translation"""
    source_text: str
    translated_text: str
    source_language: str
    target_language: str


class DocumentUploadResponse(BaseModel):
    """Response model for document upload"""
    message: str
    chunks_added: int
    document_id: str


class SearchRequest(BaseModel):
    """Request model for knowledge base search"""
    query: str = Field(..., description="Search query")
    n_results: int = Field(5, ge=1, le=20, description="Number of results")
    document_type: Optional[str] = Field(None, description="Filter by document type")


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "ClimateGenie API",
        "version": "1.0.0",
        "description": "AI-Powered Climate Adaptation Intelligence",
        "endpoints": {
            "chat": "/api/chat",
            "planning": "/api/plan",
            "funding": "/api/funding",
            "translate": "/api/translate",
            "search": "/api/search",
            "stats": "/api/stats"
        },
        "supported_languages": settings.supported_languages,
        "documentation": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "vector_store_documents": vector_store.get_document_count()
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Answer climate-related questions using RAG
    
    - **question**: Climate-related question
    - **language**: Language code for response (default: en)
    - **n_contexts**: Number of context documents to use (default: 5)
    """
    try:
        logger.info(f"Chat request: {request.question[:100]}...")
        
        result = orchestrator.process_query(
            query=request.question,
            query_type="qa",
            language=request.language,
            n_contexts=request.n_contexts
        )
        
        return ChatResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.post("/api/plan", response_model=AdaptationPlanResponse)
async def generate_adaptation_plan(request: AdaptationPlanRequest):
    """
    Generate comprehensive climate adaptation plan
    
    - **location**: Geographic location
    - **vulnerabilities**: List of climate vulnerabilities
    - **sector**: Primary sector (agriculture, water, infrastructure, etc.)
    - **resources**: Resource level (limited, moderate, substantial)
    - **time_horizon**: Planning timeframe (default: 5 years)
    - **language**: Output language (default: en)
    """
    try:
        logger.info(f"Planning request for {request.location}, sector: {request.sector}")
        
        result = orchestrator.process_query(
            query="",
            query_type="planning",
            location=request.location,
            vulnerabilities=request.vulnerabilities,
            sector=request.sector,
            resources=request.resources,
            time_horizon=request.time_horizon,
            language=request.language
        )
        
        return AdaptationPlanResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in planning endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating plan: {str(e)}")


@app.post("/api/funding", response_model=FundingResponse)
async def find_funding(request: FundingRequest):
    """
    Find matching funding opportunities for climate adaptation projects
    
    - **project_description**: Description of the adaptation project
    - **location**: Project location
    - **sector**: Primary sector
    - **budget_range**: Estimated budget needs (optional)
    - **language**: Output language (default: en)
    """
    try:
        logger.info(f"Funding request for {request.sector} project in {request.location}")
        
        result = orchestrator.process_query(
            query="",
            query_type="funding",
            project_description=request.project_description,
            location=request.location,
            sector=request.sector,
            budget_range=request.budget_range,
            language=request.language
        )
        
        return FundingResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in funding endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error finding funding: {str(e)}")


@app.post("/api/translate", response_model=TranslationResponse)
async def translate_text(request: TranslationRequest):
    """
    Translate climate content to local languages
    
    - **text**: Text to translate
    - **source_language**: Source language code
    - **target_language**: Target language code
    - **technical_level**: Technical level (general, intermediate, expert)
    """
    try:
        logger.info(f"Translation request: {request.source_language} → {request.target_language}")
        
        result = orchestrator.process_query(
            query="",
            query_type="translate",
            text=request.text,
            source_language=request.source_language,
            target_language=request.target_language,
            technical_level=request.technical_level
        )
        
        return TranslationResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in translation endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error translating text: {str(e)}")


@app.post("/api/search")
async def search_knowledge_base(request: SearchRequest):
    """
    Search the climate knowledge base
    
    - **query**: Search query
    - **n_results**: Number of results to return (default: 5)
    - **document_type**: Optional filter by document type
    """
    try:
        logger.info(f"Search request: {request.query[:100]}...")
        
        filter_metadata = None
        if request.document_type:
            filter_metadata = {"document_type": request.document_type}
        
        results = vector_store.search(
            query=request.query,
            n_results=request.n_results,
            filter_metadata=filter_metadata
        )
        
        return {
            "query": request.query,
            "results": results,
            "total_found": len(results)
        }
        
    except Exception as e:
        logger.error(f"Error in search endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error searching: {str(e)}")


@app.get("/api/stats")
async def get_statistics():
    """Get system statistics"""
    try:
        return {
            "total_documents": vector_store.get_document_count(),
            "supported_languages": len(settings.supported_languages),
            "languages": settings.supported_languages,
            "environment": settings.environment,
            "version": "1.0.0"
        }
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving stats: {str(e)}")


@app.get("/api/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    from config.settings import LANGUAGE_NAMES
    
    return {
        "languages": [
            {"code": code, "name": name}
            for code, name in LANGUAGE_NAMES.items()
        ]
    }


@app.get("/api/sectors")
async def get_climate_sectors():
    """Get list of climate sectors"""
    from config.settings import CLIMATE_SECTORS
    
    return {"sectors": CLIMATE_SECTORS}


@app.get("/api/vulnerabilities")
async def get_vulnerability_types():
    """Get list of vulnerability types"""
    from config.settings import VULNERABILITY_TYPES
    
    return {"vulnerabilities": VULNERABILITY_TYPES}


# Startup/Shutdown Events

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("ClimateGenie API starting up...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Vector store: {settings.vector_store_type}")
    logger.info(f"Documents in vector store: {vector_store.get_document_count()}")
    logger.info(f"Supported languages: {', '.join(settings.supported_languages)}")
    logger.info("API ready!")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("ClimateGenie API shutting down...")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower()
    )
