#!/usr/bin/env python3
"""
ClimateGenie Setup Script
Automates the initialization and setup process
"""

import os
import sys
from pathlib import Path
from loguru import logger

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def check_python_version():
    """Check if Python version is 3.11+"""
    if sys.version_info < (3, 11):
        logger.error(f"Python 3.11+ required. Current version: {sys.version}")
        return False
    logger.info(f"✓ Python version: {sys.version.split()[0]}")
    return True


def check_environment_file():
    """Check if .env file exists"""
    env_file = project_root / ".env"
    env_example = project_root / ".env.example"
    
    if not env_file.exists():
        if env_example.exists():
            logger.warning("⚠ .env file not found")
            response = input("Copy from .env.example? (y/n): ")
            if response.lower() == 'y':
                import shutil
                shutil.copy(env_example, env_file)
                logger.info("✓ Created .env file")
                logger.warning("⚠ Please edit .env with your API keys!")
                return False
        else:
            logger.error("✗ .env.example not found")
            return False
    else:
        logger.info("✓ .env file exists")
        
        # Check if critical variables are set
        from dotenv import load_dotenv
        load_dotenv(env_file)
        
        critical_vars = ["WATSONX_API_KEY", "WATSONX_PROJECT_ID"]
        missing = []
        
        for var in critical_vars:
            if not os.getenv(var) or os.getenv(var).startswith("your_"):
                missing.append(var)
        
        if missing:
            logger.warning(f"⚠ Please set these variables in .env: {', '.join(missing)}")
            return False
    
    return True


def create_directories():
    """Create necessary directories"""
    dirs = [
        "data/raw/ipcc",
        "data/raw/naps",
        "data/raw/funding",
        "data/raw/vulnerabilities",
        "data/processed",
        "data/chroma_db",
        "logs",
        "tests"
    ]
    
    for dir_path in dirs:
        path = project_root / dir_path
        path.mkdir(parents=True, exist_ok=True)
    
    logger.info("✓ Created directory structure")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    try:
        import fastapi
        import docling
        import chromadb
        import ibm_watsonx_ai
        import langchain
        logger.info("✓ Core dependencies installed")
        return True
    except ImportError as e:
        logger.error(f"✗ Missing dependency: {e.name}")
        logger.info("Run: pip install -r requirements.txt")
        return False


def initialize_database():
    """Initialize vector database"""
    try:
        from src.database.vector_store import VectorStore
        
        logger.info("Initializing vector database...")
        store = VectorStore()
        count = store.get_document_count()
        logger.info(f"✓ Vector database initialized ({count} documents)")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to initialize database: {str(e)}")
        return False


def test_watsonx_connection():
    """Test connection to IBM Watsonx"""
    try:
        from ibm_watsonx_ai.foundation_models import Model
        from config.settings import get_settings
        
        settings = get_settings()
        logger.info("Testing Watsonx connection...")
        
        credentials = {
            "url": settings.watsonx_url,
            "apikey": settings.watsonx_api_key
        }
        
        model = Model(
            model_id=settings.granite_model_id,
            credentials=credentials,
            project_id=settings.watsonx_project_id
        )
        
        # Try a simple generation
        result = model.generate_text("Test")
        logger.info("✓ Watsonx connection successful")
        return True
    except Exception as e:
        logger.error(f"✗ Watsonx connection failed: {str(e)}")
        logger.info("Please check your API key and project ID in .env")
        return False


def download_sample_documents():
    """Guide user to download sample documents"""
    logger.info("\n📄 Document Collection")
    logger.info("To get started, you need climate documents. Here are some sources:")
    logger.info("")
    logger.info("1. IPCC AR6 Reports:")
    logger.info("   https://www.ipcc.ch/report/ar6/wg2/downloads/report/IPCC_AR6_WGII_SummaryForPolicymakers.pdf")
    logger.info("")
    logger.info("2. National Adaptation Plans:")
    logger.info("   https://unfccc.int/topics/adaptation-and-resilience/workstreams/national-adaptation-plans/napcentral")
    logger.info("")
    logger.info("3. Green Climate Fund:")
    logger.info("   https://www.greenclimate.fund/document-category/funding-proposals")
    logger.info("")
    logger.info("4. Adaptation Fund:")
    logger.info("   https://www.adaptation-fund.org/projects-programmes/")
    logger.info("")
    logger.info(f"Place downloaded PDFs in: {project_root}/data/raw/")
    logger.info("")


def run_setup():
    """Run complete setup process"""
    logger.info("=" * 60)
    logger.info("ClimateGenie Setup")
    logger.info("=" * 60)
    logger.info("")
    
    steps = [
        ("Checking Python version", check_python_version),
        ("Checking dependencies", check_dependencies),
        ("Creating directories", create_directories),
        ("Checking environment file", check_environment_file),
    ]
    
    all_passed = True
    
    for step_name, step_func in steps:
        logger.info(f"\n{step_name}...")
        if not step_func():
            all_passed = False
    
    if not all_passed:
        logger.error("\n✗ Setup incomplete. Please address the issues above.")
        return False
    
    # Optional steps
    logger.info("\nOptional: Test Watsonx connection...")
    response = input("Test now? (y/n): ")
    if response.lower() == 'y':
        test_watsonx_connection()
    
    logger.info("\nOptional: Initialize vector database...")
    response = input("Initialize now? (y/n): ")
    if response.lower() == 'y':
        initialize_database()
    
    logger.info("\n" + "=" * 60)
    logger.info("✓ Setup Complete!")
    logger.info("=" * 60)
    logger.info("")
    logger.info("Next steps:")
    logger.info("1. Add documents to data/raw/")
    logger.info("2. Run: python scripts/process_documents.py")
    logger.info("3. Start API: cd src/api && uvicorn main:app --reload")
    logger.info("4. Visit: http://localhost:8000/docs")
    logger.info("")
    
    download_sample_documents()
    
    return True


if __name__ == "__main__":
    try:
        run_setup()
    except KeyboardInterrupt:
        logger.info("\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Setup failed: {str(e)}")
        sys.exit(1)
