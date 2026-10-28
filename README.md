# Mechanical Bridge 🛠️🌉

An end-to-end Predictive Maintenance & Decision Agent platform built for turbofan engine Remaining Useful Life (RUL) estimation using C-MAPSS dataset, LangGraph orchestration, RAG failure mode intelligence, and decision integration.

## 🏗️ Architecture Overview

```
[ C-MAPSS Sensor Data ] ──> [ Data Pipeline & Feature Eng ] ──> [ Predictive Models (LSTM/CNN/RF) ]
                                                                             │
                                                                       RUL + Uncertainty
                                                                             │
[ RAG VectorStore (FMEA) ] ──> [ LangGraph Maintenance Agent ] <─────────────┘
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼                                     ▼
           [ Maintenance Brief Report ]            [ Procurement / Order Drafting ]
```

## 📁 Repository Structure

- `data/`: Raw, processed C-MAPSS FD001 data and external FMEA documentation.
- `notebooks/`: Exploratory Data Analysis (EDA) and model experimentation notebooks.
- `src/`: Core package containing data loader, ML models, RAG vector store, LangGraph agent, decision logic, and reporting.
- `app/`: FastAPI server for REST API inference and Streamlit UI demo dashboard.
- `db/`: SQLite database for mock inventory tracking.
- `tests/`: Automated unit and end-to-end pytest suite.
- `scripts/`: DB seeding and CLI model training scripts.

## 🚀 Quickstart

### 1. Environment Setup
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

### 2. Seed Database & Train Baseline Model
```bash
python scripts/seed_inventory_db.py
python scripts/train.py --model baseline
```

### 3. Run FastAPI & Streamlit UI
```bash
uvicorn app.api:app --reload --port 8000
streamlit run app/ui.py
```

### 4. Running with Docker Compose
```bash
docker-compose up --build
```
