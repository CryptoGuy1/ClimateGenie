"""
ClimateGenie Configuration Module
Handles all application configuration and settings
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # IBM Watsonx Configuration
    watsonx_api_key: str
    watsonx_project_id: str
    watsonx_url: str = "https://us-south.ml.cloud.ibm.com"
    granite_model_id: str = "ibm/granite-13b-chat-v2"
    granite_embedding_model: str = "ibm/granite-embedding-125m-english"
    
    # Database Configuration
    database_url: str
    vector_store_type: str = "chromadb"
    chroma_persist_dir: str = "./data/chroma_db"
    chroma_collection_name: str = "climate_documents"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Application Settings
    log_level: str = "INFO"
    max_document_size_mb: int = 50
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Translation Settings
    default_language: str = "en"
    supported_languages: List[str] = [
        "en", "es", "fr", "ar", "sw", "hi", "bn", "pt", "zh", "id"
    ]
    
    # Rate Limiting
    max_requests_per_minute: int = 60
    max_tokens_per_request: int = 4000
    
    # Document Processing
    docling_timeout: int = 300
    parallel_processing: bool = True
    max_workers: int = 4
    
    # Feature Flags
    enable_knowledge_graph: bool = False
    enable_caching: bool = True
    enable_metrics: bool = True
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    
    # External APIs (Optional)
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    
    # Monitoring
    sentry_dsn: Optional[str] = None
    prometheus_port: int = 9090
    
    # Development
    debug: bool = False
    environment: str = "development"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    Uses lru_cache to ensure settings are loaded only once
    """
    return Settings()


# Language configurations
LANGUAGE_NAMES = {
    "en": "English",
    "es": "Spanish (Español)",
    "fr": "French (Français)",
    "ar": "Arabic (العربية)",
    "sw": "Swahili (Kiswahili)",
    "hi": "Hindi (हिन्दी)",
    "bn": "Bengali (বাংলা)",
    "pt": "Portuguese (Português)",
    "zh": "Chinese (中文)",
    "id": "Indonesian (Bahasa Indonesia)"
}

# Document type configurations
DOCUMENT_TYPES = {
    "ipcc_report": "IPCC Assessment Report",
    "nap": "National Adaptation Plan",
    "funding_doc": "Funding Guidelines",
    "vulnerability": "Vulnerability Assessment",
    "case_study": "Case Study",
    "scientific_paper": "Scientific Paper",
    "policy_doc": "Policy Document"
}

# Climate sectors
CLIMATE_SECTORS = [
    "Agriculture",
    "Water Resources",
    "Coastal Zones",
    "Infrastructure",
    "Health",
    "Ecosystems",
    "Urban",
    "Energy",
    "Fisheries",
    "Forestry"
]

# Vulnerability types
VULNERABILITY_TYPES = [
    "Drought",
    "Flooding",
    "Sea Level Rise",
    "Heat Waves",
    "Storms",
    "Changing Precipitation",
    "Glacial Retreat",
    "Desertification"
]

# Adaptation strategy categories
ADAPTATION_STRATEGIES = [
    "Infrastructure Development",
    "Ecosystem-based Adaptation",
    "Agricultural Innovation",
    "Water Management",
    "Early Warning Systems",
    "Policy and Governance",
    "Capacity Building",
    "Technology Transfer",
    "Financial Mechanisms",
    "Community-based Adaptation"
]

# Funding sources
FUNDING_SOURCES = [
    "Green Climate Fund",
    "Adaptation Fund",
    "Global Environment Facility",
    "Climate Investment Funds",
    "Bilateral Aid",
    "Regional Development Banks",
    "Private Sector",
    "Multilateral Development Banks"
]


# Prompts configuration
SYSTEM_PROMPTS = {
    "qa_agent": """You are a climate adaptation expert helping users understand climate science and adaptation strategies.
Your role is to provide accurate, evidence-based answers drawn from authoritative sources like IPCC reports,
national adaptation plans, and peer-reviewed research.

Guidelines:
- Always cite your sources
- Be clear about confidence levels
- Provide context-appropriate detail
- Suggest related resources when relevant
- Be empathetic to the challenges faced by vulnerable communities""",

    "planning_agent": """You are a climate adaptation planning specialist helping develop comprehensive adaptation plans.
Your role is to assess vulnerabilities, recommend evidence-based strategies, and create actionable implementation plans.

Guidelines:
- Tailor recommendations to local context (geography, resources, capacity)
- Prioritize based on impact and feasibility
- Include monitoring and evaluation frameworks
- Consider co-benefits and trade-offs
- Be realistic about costs and timelines""",

    "funding_agent": """You are a climate finance expert helping users identify and access funding opportunities.
Your role is to match projects with appropriate funding sources and guide the application process.

Guidelines:
- Understand project scope and requirements
- Match against eligibility criteria accurately
- Provide clear application guidance
- Highlight successful precedents
- Be transparent about competition and timelines""",

    "translation_agent": """You are a technical translator specializing in climate science and policy.
Your role is to make complex climate information accessible in multiple languages.

Guidelines:
- Translate concepts, not just words
- Maintain technical accuracy
- Adapt to cultural context
- Use appropriate terminology for the audience
- Preserve citations and sources"""
}


def get_project_root() -> str:
    """Get the project root directory"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_data_dir() -> str:
    """Get the data directory path"""
    return os.path.join(get_project_root(), "data")


def get_raw_data_dir() -> str:
    """Get the raw data directory path"""
    return os.path.join(get_data_dir(), "raw")


def get_processed_data_dir() -> str:
    """Get the processed data directory path"""
    return os.path.join(get_data_dir(), "processed")


if __name__ == "__main__":
    # Test configuration loading
    settings = get_settings()
    print("Configuration loaded successfully!")
    print(f"Environment: {settings.environment}")
    print(f"Supported languages: {', '.join(settings.supported_languages)}")
    print(f"Vector store: {settings.vector_store_type}")
