"""Configuration parameters, thresholds, and paths."""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Data Paths
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXTERNAL_DATA_DIR = DATA_DIR / "external"

# Model Paths
MODEL_DIR = BASE_DIR / "models"
VECTORSTORE_DIR = BASE_DIR / "src" / "rag" / "vectorstore"
DB_PATH = BASE_DIR / os.getenv("DB_PATH", "db/mock_inventory.sqlite")

# Thresholds & Configs
MAX_RUL_CLIP = 125  # Piecewise-linear RUL cap
CRITICAL_RUL_THRESHOLD = 30  # Days/cycles before maintenance required
WARN_RUL_THRESHOLD = 50

# API Keys & Services
TYPESAFE_API_KEY = os.getenv("TYPESAFE_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
