from typing import TypedDict, Any
from langgraph.graph import StateGraph, END

from src.models.inference import predict_rul
from src.decisions import rules
from src.rag.retriever import Retriever
from src.reporting.report_writer import write_report
from src.data.features import SENSOR_COLS
from src.agent import procurement

_retriever = None
def get_retriever():
    global _retriever          # load once: the models are big
    if _retriever is None:
        _retriever = Retriever()
    return _retriever

class State(TypedDict, total=False):
    engine_df: Any
    prediction: dict
    sensor_changes: dict
    critical: bool
    urgency: str
    mode: str
    context: str
    report: str
    order_draft: dict
    order_issues: list

def predict_node(state):
    df = state["engine_df"]
    changes = {
        s: float(df[s].iloc[-10:].mean() - df[s].iloc[:10].mean())
        for s in SENSOR_COLS
    }
    return {"prediction": predict_rul(df), "sensor_changes": changes}

def decide_node(state):
    p = state["prediction"]
    return {
        "critical": rules.is_critical(p["rul"], p["ci_low"]),
        "urgency": rules.urgency(p["ci_low"]),
        "mode": rules.failure_mode(state["sensor_changes"]),
    }

def retrieve_node(state):
    q = f"{state['mode']} sensor signature symptoms maintenance action"
    chunks = get_retriever().query(q, k=5, final_k=2)
    return {"context": "\n\n".join(c["text"] for c in chunks)}

def report_node(state):
    p = state["prediction"]
    changes = state["sensor_changes"]

    key = {s: changes[s] for s in rules.SIGNATURE if s in changes}
    movers = dict(sorted(changes.items(), key=lambda kv: abs(kv[1]), reverse=True)[:3])
    shown = {**key, **movers}

    text = write_report(
        rul=round(p["rul"]),
        confidence=f"{p['ci_low']:.0f}-{p['ci_high']:.0f}",
        sensor_changes=shown,
        retrieved_chunk=state["context"],
    )
    return {"report": text}

def healthy_node(state):
    p = state["prediction"]
    return {"report": f"No action needed. Estimated RUL {p['rul']:.0f} "
                      f"cycles (>= {p['ci_low']:.0f})."}

def order_node(state):
    engine_id = int(state["engine_df"]["engine_id"].iloc[0])
    draft = procurement.draft_order(
        mode=state["mode"],
        urgency=state["urgency"],
        prediction=state["prediction"],
        engine_id=engine_id,
    )
    if draft is None:
        return {"order_draft": None,
                "order_issues": ["no part is mapped to this failure mode"]}
    return {"order_draft": draft,
            "order_issues": procurement.validate_draft(draft)}

def build_graph():
    g = StateGraph(State)
    g.add_node("predict", predict_node)
    g.add_node("decide", decide_node)
    g.add_node("retrieve", retrieve_node)
    g.add_node("report", report_node)
    g.add_node("healthy", healthy_node)
    g.add_node("order", order_node)

    g.set_entry_point("predict")
    g.add_edge("predict", "decide")
    g.add_conditional_edges(
        "decide",
        lambda s: "retrieve" if s["critical"] else "healthy",
        {"retrieve": "retrieve", "healthy": "healthy"},
    )
    g.add_edge("retrieve", "report")
    g.add_edge("report", "order")
    g.add_edge("order", END)
    g.add_edge("healthy", END)
    return g.compile()
