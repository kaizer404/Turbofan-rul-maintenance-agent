# ✈️ Turbofan RUL Prediction & Maintenance Agent

![Python](https://img.shields.io/badge/Python-3.10.11-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Random_Forest-F7931E?logo=scikit-learn&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-LSTM_%2F_CNN-EE4C2C?logo=pytorch&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Workflow-1C3C3C)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)

An end-to-end predictive maintenance and agentic workflow system built on the **NASA C-MAPSS (FD001)** turbofan degradation dataset. The system forecasts engine **Remaining Useful Life (RUL)** from multi-sensor time-series telemetry, flags imminent failures using empirical uncertainty bounds, generates grounded engineering briefs using **Retrieval-Augmented Generation (RAG)**, and stages human-in-the-loop (HITL) spare-part orders.

> **Core design principle:** use classical ML for numerical forecasting, plain code for business thresholds, and an LLM only for grounded text synthesis, and only when an engine needs attention.

---

## 🎥 System Demo

> 🚧 **TODO:** *[Insert 2-minute demo video link or screenshot here]*

---

## 🏗️ System Architecture & Workflow

The pipeline is a conditional state graph built with **LangGraph** (`src/agent/graph.py`). Healthy engines skip the retrieval and LLM steps entirely, which saves latency and cost.

```text
[ Multi-Sensor Telemetry History (30+ Cycles) ]
                       │
                       ▼
       ┌───────────────────────────────┐
       │   RUL Model (Random Forest)   │ ──► Outputs Point RUL + Empirical 80% Range
       └───────────────┬───────────────┘
                       │
                       ▼
       ┌───────────────────────────────┐
       │   Rule-Based Decision Engine  │ ──► Evaluates Criticality, Urgency & Fault Mode
       └───────┬───────────────┬───────┘
               │               │
      (Healthy)│               │(Critical: Lower Bound ≤ 20 Cycles)
               ▼               ▼
      [ "No Action" ]  ┌────────────────────────────────────────────┐
        Fast Exit      │ 1. Retrieve & Rerank Failure-Mode Docs     │
                       │    (FAISS + Local NVIDIA Nemotron Models)  │
                       ├────────────────────────────────────────────┤
                       │ 2. Grounded Maintenance Brief Generation   │
                       │    (LLM restricted to observed sensor Δs)  │
                       ├────────────────────────────────────────────┤
                       │ 3. Stage Spare-Part Order Draft            │
                       │    (Server-side staging, not editable by   │
                       │     the client)                            │
                       └─────────────────────┬──────────────────────┘
                                             │
                                             ▼
                              [ Human Engineer Clicks Confirm ]
                                             │
                                             ▼
                              [ Order Committed to SQLite DB ]
```

---

## 📊 Empirical Results & Model Evaluation

All evaluations use a capped RUL target (maximum 125 cycles) to focus the regression on the active degradation regime.

### 1. Architecture comparison (validation set)

Evaluated with an engine-level 80/20 split (80 training engines, 20 held-out validation engines) so that cycles of the same engine never appear in both sets.

| Model architecture | Validation RMSE (cycles) | Validation MAE (cycles) | Notes |
|---|---|---|---|
| Random Forest (selected) | 12.21 | 8.47 | Engineered rolling and trend features |
| LSTM (2 layers, 64 hidden) | 12.63 | 8.77 | Competitive; works on 30-cycle sequence windows |
| Temporal 1D-CNN | 13.48 | 10.27 | Keeps the time dimension before the dense layers |
| Baseline 1D-CNN (global average pooling) | 20.22 | 15.55 | Pooling collapsed the 30-cycle window |

The Random Forest and LSTM differ by about 0.4 cycles on only 20 validation engines, so treat them as comparable. The Random Forest was kept because it scored best and is simpler.

### 2. Official NASA FD001 test-set performance

Evaluated on all 100 official test engines using the production Random Forest pipeline:

| Evaluation target | Test RMSE | Test MAE | Mean bias |
|---|---|---|---|
| Capped RUL (max 125 cycles) | 15.09 | 10.33 | +3.90 |
| Uncapped true RUL | 15.89 | 11.40 | +2.83 |

A positive mean bias means the model overestimates remaining life on average, most noticeably in mid-life (see Limitations).

### 3. Alert threshold calibration

An alert fires when the lower bound of the RUL range is at or below the threshold. Evaluated per cycle (from cycle 30 onward) on the validation engines, where "action required" means true RUL <= 30:

| Threshold (cycles) | Recall | Precision | False-alarm rate | Comment |
|---|---|---|---|---|
| 10 | 0.94 | 0.86 | 0.03 | Fewest false alarms, misses about 6% |
| **20 (active setting)** | 0.98 | 0.72 | 0.08 | Chosen: 98% recall with moderate false alarms |
| 30 | 1.00 | 0.59 | 0.15 | No missed cycles, more false alarms |
| 40 | 1.00 | 0.49 | 0.22 | High false-alarm rate |
| 50 | 1.00 | 0.43 | 0.28 | High false-alarm rate |
| 60 | 1.00 | 0.39 | 0.34 | High false-alarm rate |
| 70 | 1.00 | 0.35 | 0.40 | High false-alarm rate |

### 4. Test-set alert check (per engine)

On the 100 official test engines (each cut at one point in its life), 25 had
true RUL <= 30 and needed action. At threshold 20 the alert caught all 25 with
4 false alarms (precision about 0.86). Threshold 10 caught 23 (2 missed,
3 false alarms); threshold 30 caught 25 with 7 false alarms. The ~80% range
contained the true (capped) RUL for 89% of test engines. With only 25 positive
cases, zero misses is consistent with a true miss rate of up to roughly 12%.
How far in advance the alert fires is not measured.

### 5. Retrieval evaluation

13 hand-written questions, each with a known chunk in the reference corpus
(about 40 chunks). The right chunk appeared in the returned results:

| Mode | Hit rate |
|---|---|
| Embedding search, top 1 | 6/13 |
| Embedding search, top 2 | 8/13 |
| Embedding + reranker, top 1 | 10/13 |
| Embedding + reranker, top 2 (used by the pipeline) | 12/13 |

The questions were written after reading the documents, the corpus is small,
and "hit" only checks that the right text was retrieved, not that the report
uses it well.

### 6. Report faithfulness evaluation

The pipeline was run on 15 critical test engines and each generated brief was
checked automatically: length (<= 180 words), mentions of sensors the model was
never given, quoted numbers against the measured changes, and whether the brief
admits it when the data contradicts the reference failure signature. Mentions
of causes outside the reference corpus (for example "control logic" or
"calibration") were counted with a small keyword list.

| | Run 1 | Run 2 (after correcting a reference document) |
|---|---|---|
| Passed all automatic checks | 12/15 | 15/15 |
| Mentioned causes outside the corpus | 13/15 | 7/15 |
| Admitted a data/reference mismatch when needed | 15/15 | 15/15 |

Run 1 flagged three reports (one cited an ungiven sensor, two quoted the wrong
sign for Ps30). Reading the reports also showed a repeated error: the model
called a falling phi "unexpected", because the reference document did not state
that phi normally falls in FD001. The document was corrected and the index
rebuilt before run 2. Limits: 15 reports, LLM output varies between runs, the
checks are simple text matching, and they measure faithfulness to the inputs,
not the quality of the advice.
---

## 🧠 Key Engineering Decisions

- **Engine-level validation split.** Consecutive cycles from one engine are highly correlated, so a random row split would leak information. Whole engines are held out instead.
- **Capped RUL target (125 cycles).** Early in an engine's life the sensors carry little information about remaining life. Capping the target keeps the model focused on the degradation region.
- **Engineered features matched or beat the deep models.** Strictly causal, per-engine features (rolling mean, std, min, max and range over 5-20 cycles, short and long trends, and change from the engine's starting values) gave a Random Forest that scored at least as well as the LSTM and 1D-CNN while staying easy to inspect.
- **Removing global average pooling from the CNN.** The first 1D-CNN averaged the whole 30-cycle window into one summary. Keeping the time dimension before the dense layers, with everything else unchanged, reduced validation RMSE by 33% (from 20.22 to 13.48).
- **Empirical prediction range instead of tree variance.** Tree spread measures how much the trees agree, not how wrong they are, and they often agree on a wrong answer. The range is built from held-out errors (10th to 90th percentile).
- **Deterministic rules for decisions.** Thresholds, urgency levels and order quantities have exact answers, so they are plain Python rules (`src/decisions/rules.py`), not LLM output.
- **Reference documents checked against the data.** Early drafts of the reference documents described some sensors moving in the wrong direction. Measuring the trends in the dataset exposed this, and the documents were corrected and the index rebuilt.
- **Fact-grounded report prompt.** The prompt passes the measured sensor changes together with each sensor's symbol, and tells the LLM to say so when the observed trends do not match the retrieved reference text.
- **Human-approved procurement.** The agent only drafts orders. Drafts are stored on the server and confirmed by id, so a client cannot alter an order, and each draft can be confirmed only once.

---

## ⚠️ Limitations & Production Readiness

This repository is a prototype. The current limits:

- **Mid-life predictions are the weakest.** Scored only at cycles 80-150, validation RMSE rises to about 15.5 with a +4.0 cycle bias. The worst single miss was predicting 114 cycles remaining when the true value was 72. Engines in early degradation can go unflagged.
- **The prediction range is approximate.** It was built from about 70
  held-out validation predictions on 20 engines. On the 100 official test
  engines it contained the true RUL 89% of the time, though both the range and
  the target are capped at 125, which flatters coverage for healthy engines.
- **Alert statistics are per cycle.** Cycles of one engine are correlated, so real performance is likely lower than the table suggests.
- **Single fault mode and operating condition.** FD001 simulates only high-pressure compressor (HPC) degradation at one operating condition. FD003 and FD004 add a second fault mode, and FD002 and FD004 add multiple operating conditions, so supporting them would need a larger failure-mode rule set.
- **Cycles versus calendar days.** RUL is in flight cycles while supplier lead times are in days. Comparing them needs an aircraft utilisation rate (cycles per day) and a cost model for choosing thresholds.
- **Prototype security.** Order drafts are held in server memory, confirmed orders go to a local SQLite file, and the API has no authentication or physical range checks on sensor values.
- **Library version.** `baseline_rf.pkl` was saved under scikit-learn 1.9.1, but the pinned environment uses 1.7.2, which loads it with a version warning. All reported metrics were produced in the pinned 1.7.2 environment.
- **Reports are LLM-written** and should be reviewed by an engineer. In a
  15-report check, all admitted data/reference mismatches, but about half still
  mentioned causes that are not in the reference corpus.
---

## 📂 Project Structure

```text
├── data/
│   └── raw/                  # Place NASA C-MAPSS FD001 txt files here
├── models/                   # Random Forest, feature list and error quantiles
├── notebooks/                # EDA, LSTM/CNN experiments, stage-by-stage tests
├── src/
│   ├── data/                 # Data loading, RUL labelling, causal features
│   ├── models/               # Inference (predict_rul + calibrated range)
│   ├── rag/                  # Reference corpus, ingest.py (FAISS), retriever
│   ├── decisions/            # Rules: criticality, urgency, failure mode
│   ├── agent/                # LangGraph workflow, SQLite procurement + approval
│   └── reporting/            # LLM maintenance-brief generator
└── app/
    ├── api.py                # FastAPI backend
    ├── schemas.py            # Pydantic request/response models
    └── ui.py                 # Streamlit dashboard
```

---

## 🚀 Getting Started

### Prerequisites

- OS: developed and tested on Windows with a single NVIDIA GPU
- Python: 3.10.11
- An NVIDIA API key (for the hosted Nemotron LLM)

### 1. Installation and data

```bash
git clone https://github.com/kaizer404/Turbofan-rul-maintenance-agent.git
cd Turbofan-rul-maintenance-agent
pip install -r requirements.txt
```

Download the NASA C-MAPSS dataset from the NASA Prognostics Center of Excellence data repository and place these files in `data/raw/`:

- `train_FD001.txt`
- `test_FD001.txt`
- `RUL_FD001.txt`

### 2. Environment configuration

Copy the example environment file, then open `.env` and set your key:

```bash
cp .env.example .env
# edit .env:  NVIDIA_API_KEY=your_key_here
```

### 3. Build the retrieval index

The first run downloads two roughly 1B-parameter NVIDIA Nemotron embedding and reranking models from Hugging Face.

```bash
python src/rag/ingest.py
```

### 4. Launch the application

Terminal 1, the API:

```bash
python -m uvicorn app.api:app
```

Terminal 2, the dashboard:

```bash
python -m streamlit run app/ui.py
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Service health check |
| POST | `/predict` | RUL prediction, decision rules, and the retrieval + report workflow |
| POST | `/orders/confirm` | Confirms a server-side order draft by id and stores it in SQLite |
| GET | `/orders` | Lists confirmed orders |

`POST /predict` needs at least 30 cycles of history, with all 24 raw channels (3 operating settings and 21 sensors) per cycle. Invalid input returns HTTP 422.

---

## 🛠️ Tech Stack

- **Machine learning and data:** Python, pandas, scikit-learn (Random Forest), PyTorch (LSTM and 1D-CNN experiments)
- **Agent workflow and retrieval:** LangGraph, FAISS, sentence-transformers, locally run NVIDIA Nemotron embedding and reranking models, a Nemotron LLM through NVIDIA's hosted OpenAI-compatible API
- **Backend and frontend:** FastAPI, Pydantic, Streamlit, SQLite

---

## 📚 Citation & Acknowledgments

Dataset provided by the NASA Prognostics Center of Excellence:

A. Saxena, K. Goebel, D. Simon, and N. Eklund, "Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation," in Proceedings of the 1st International Conference on Prognostics and Health Management (PHM08), Denver, CO, Oct 2008.

---

## 👤 Author

Kaizer ([@kaizer404](https://github.com/kaizer404))