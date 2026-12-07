
import os
from pathlib import Path

# Project directories
AGENT_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = AGENT_DIR.parent

# Environment configuration
ENVIRONMENT = os.getenv("EDUSAATHI_ENV", "development")
DEBUG = ENVIRONMENT == "development"

# AI model configuration
MODEL_PROVIDER = "lm_studio"
MODEL_NAME = os.getenv(
    "EDUSAATHI_MODEL",
    "lm_studio/qwen/qwen3.5-9b"
)
MODEL_API_BASE = os.getenv(
    "LM_STUDIO_API_BASE",
    "http://localhost:1234/v1"
)

# Database configuration
DATABASE_PATH = AGENT_DIR / "memory" / "edusaathi.db"

# Framework configuration
FRAMEWORK_ID = "EDUS-PF"
FRAMEWORK_VERSION = "1.0.0"
TOTAL_PARAMETERS = 45

# RAG configuration
VECTOR_STORE_PATH = AGENT_DIR / "rag" / "vector_db"
KNOWLEDGE_PATH = AGENT_DIR / "knowledge"

# Application configuration
APP_NAME = "EduSaathi"
APP_VERSION = "1.0.0"
