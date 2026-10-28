import logging
import threading
import uuid
from contextlib import asynccontextmanager


import pandas as pd
from fastapi import FastAPI, HTTPException

from app.schemas import ConfirmRequest, PredictRequest, PredictResponse
from src.agent import graph as graph_module
from src.agent import procurement

logger = logging.getLogger("mechanical_bridge")

_graph = None
_graph_lock = threading.Lock()      # the models run on one GPU: one request at a time
_drafts: dict[str, dict] = {}       # order drafts waiting for human approval


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _graph
    graph_module.get_retriever()    # load the embed/rerank models once, at startup
    _graph = graph_module.build_graph()
    yield


app = FastAPI(title="mechanical-bridge: engine RUL and maintenance API",
              lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "graph_loaded": _graph is not None}


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    df = pd.DataFrame(req.readings)
    df["engine_id"] = req.engine_id
    df["cycle"] = df["cycle"].astype(int)
    df = df.sort_values("cycle").reset_index(drop=True)

    try:
        with _graph_lock:
            out = _graph.invoke({"engine_df": df})
    except Exception:
        logger.exception("graph run failed")
        raise HTTPException(status_code=500, detail="Prediction pipeline failed. See server log.")

    pred = out["prediction"]
    draft = out.get("order_draft")
    issues = out.get("order_issues", [])

    draft_id = None
    if draft and not issues:
        draft_id = uuid.uuid4().hex
        _drafts[draft_id] = draft

    return PredictResponse(
        engine_id=req.engine_id,
        rul=pred["rul"],
        ci_low=pred["ci_low"],
        ci_high=pred["ci_high"],
        critical=out["critical"],
        urgency=out["urgency"],
        failure_mode=out["mode"],
        report=out["report"],
        order_draft=draft,
        order_issues=issues,
        draft_id=draft_id,
    )


@app.post("/orders/confirm")
def confirm(req: ConfirmRequest):
    draft = _drafts.pop(req.draft_id, None)     # pop: a draft can be confirmed once
    if draft is None:
        raise HTTPException(status_code=404, detail="Unknown or already used draft_id.")
    try:
        order_id = procurement.confirm_order(draft)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return {"order_id": order_id, "status": "placed"}


@app.get("/orders")
def orders():
    return procurement.list_orders()