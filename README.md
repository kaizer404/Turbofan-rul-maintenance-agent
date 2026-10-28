Turbofan RUL & Maintenance Agent

Predicts the Remaining Useful Life (RUL) of turbofan engines from sensor history (NASA C-MAPSS FD001), flags engines that are close to failure, writes a grounded maintenance brief using retrieval-augmented generation, and drafts a spare-part order that a human must approve before anything is recorded.

The design rule: a regular ML model does the numerical prediction; the LLM is only used to write text, and only when a report is actually needed.

Demo

TODO-FILL: add a link to the 2-minute demo video.

How it works
sensor history
      |
      v
RUL model (Random Forest) --> predicted RUL + ~80% range
      |
      v
rule-based decision: critical? urgency? failure mode?
      |                                  |
   healthy                            critical
      |                                  |
 "no action"             retrieve + rerank failure-mode text
                                         |
                      LLM writes a brief using only the observed
                      sensor changes and the retrieved reference text
                                         |
                           draft a parts order (simulated)
                                         |
              human clicks Confirm --> order stored in SQLite

The pipeline is a LangGraph graph (src/agent/graph.py). Healthy engines skip retrieval and the LLM call entirely.

Results

All numbers use RUL capped at 125 cycles, which matches the training target.

Model comparison (engine-level 80/20 split: 80 training engines, 20 held-out validation engines):

Model	RMSE	MAE
Random Forest (final model)	12.21	8.47
LSTM (2 layers, 64 hidden)	12.63	8.77
Temporal 1D-CNN	13.48	10.27
First 1D-CNN (global average pooling)	20.22	15.55

Official FD001 test set (100 engines, Random Forest pipeline):

Target	RMSE	MAE	Mean bias
Capped at 125	15.09	10.33	+3.90
Uncapped	15.89	11.40	+2.83

The model overestimates remaining life on average, and mid-life predictions are the weakest (see Limitations).

Alert threshold analysis. The alert fires when the lower bound of the RUL range is at or below a threshold. Measured on validation engines, per cycle (cycle 30 onward), where "needs action" means true RUL <= 30:

Threshold	Recall	Precision	False-alarm rate
10	0.94	0.86	0.03
20	0.98	0.72	0.08
30	1.00	0.59	0.15
40	1.00	0.49	0.22
50	1.00	0.43	0.28
60	1.00	0.39	0.34
70	1.00	0.35	0.40

Current setting: 20.

Key design decisions
Engine-level validation split. Rows from one engine are near-copies of each other, so a random row split would leak information. Whole engines are held out instead.
RUL capped at 125. Early in an engine's life the sensors carry little information about how much life remains, so the target is capped to focus the model on the degradation region.
Random Forest over deep models. It had the best validation scores, and it is simpler. Features are computed per engine from past cycles only (rolling mean/std/min/max/range over 5-20 cycles, short and long trends, change from the engine's starting value).
CNN experiment. The first CNN ended in global average pooling, which collapses the 30-cycle window to one number. Removing it, with everything else unchanged, cut RMSE from 20.22 to 13.48.
Empirical prediction range. The range comes from real held-out errors (10th to 90th percentile), not from the spread across trees, because the trees agreed with each other even when they were wrong.
Rules, not an LLM, for decisions. Thresholds and quantity limits have exact answers, so they are plain code (src/decisions/rules.py).
Reference text checked against the data. The first version of the reference documents described some sensors moving the wrong way. Measuring the trends in the dataset exposed this, and the documents were corrected.
The LLM only sees observed facts. The report prompt passes each sensor's measured change with its symbol, and instructs the model to say so when observed trends do not match the reference failure mode.
Human-in-the-loop ordering. The graph only drafts an order. Drafts are stored server-side and confirmed by id, so the client cannot alter an order, and a draft can be confirmed only once.
Limitations
Mid-life predictions are the weakest. Scored at cycles 80-150 only, the validation RMSE is about 15.5 with an average bias of +4.0 cycles. The worst single misses were about +40 cycles (for example, predicting 114 cycles left for an engine with 72). Such engines can be classed as "no action needed".
The prediction range is approximate. It targets about 80% coverage, is built from roughly 70 held-out predictions on 20 engines, and was calibrated on the same data it was checked on.
Alert statistics are per cycle, and cycles of one engine are correlated. Real performance is likely somewhat lower than the table shows.
Single fault mode, single operating condition. FD001 contains only high-pressure-compressor degradation. The failure-mode rule is a simple sensor-direction check and will also match some healthy engines; it only matters once an engine is flagged critical.
Decision thresholds were chosen by judgment and a validation table, not a cost model. Part lead times are in days while RUL is in flight cycles, and the two cannot be compared without flight-rate data.
Reports are LLM-written and should be reviewed by an engineer.
Procurement is simulated. Part IDs, stock and suppliers are fictional, and orders are written to a local SQLite file. In production this would integrate with a real purchasing system.
The API has no authentication, drafts are held in memory, and sensor values are not range-checked. It is a demo, not a production service.
Model file / library versions. baseline_rf.pkl was saved under scikit-learn 1.9.1 but the pinned environment uses 1.7.2, which loads it with a version warning. Results in this README were produced in the pinned environment.
Project structure
src/
  data/        loading, RUL labelling, feature engineering
  models/      inference (predict_rul + calibrated range)
  rag/         corpus/, ingest.py (build FAISS index), retriever.py
  decisions/   rules.py (critical / urgency / failure mode)
  agent/       graph.py (LangGraph), procurement.py (SQLite mock + approval)
  reporting/   report_writer.py (LLM call)
app/           api.py (FastAPI), schemas.py, ui.py (Streamlit)
models/        trained model, feature list, error quantiles
notebooks/     EDA, model experiments, tests of each stage
Setup and run

Developed on Windows with a single NVIDIA GPU. Python version: Python 3.10.11.

bash
pip install -r requirements.txt
Download NASA C-MAPSS from the NASA Prognostics Center of Excellence data repository and place train_FD001.txt, test_FD001.txt and RUL_FD001.txt in data/raw/.
Copy .env.example to .env and set NVIDIA_API_KEY.
Build the retrieval index: python src/rag/ingest.py (the first run downloads two ~1B-parameter models from Hugging Face).
Start the API: python -m uvicorn app.api:app
In a second terminal, start the page: python -m streamlit run app/ui.py

API endpoints: GET /health, POST /predict, POST /orders/confirm, GET /orders. A prediction needs at least 30 cycles of history and all 24 raw channels (3 settings + 21 sensors) per cycle; bad input returns HTTP 422.

Tech stack

Python, pandas, scikit-learn, PyTorch (LSTM/CNN experiments), LangGraph, sentence-transformers + FAISS (retrieval), NVIDIA Nemotron embedding and reranking models (run locally), a Nemotron LLM through NVIDIA's hosted OpenAI-compatible API (report writing), FastAPI, Streamlit, SQLite.

Data

NASA C-MAPSS turbofan degradation simulation (Saxena et al., 2008). Not included in this repository.

Author

Kaizer (GitHub: kaizer404)