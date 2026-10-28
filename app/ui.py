import sys
from pathlib import Path

# let "from src..." imports work when Streamlit runs this file
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import requests
import streamlit as st

from src.data.loader import COLUMN_NAMES, load_test_data, load_test_rul

READING_COLS = [c for c in COLUMN_NAMES if c != "engine_id"]

SENSOR_LABELS = {
    "sensor_4": "T50 - LPT outlet temperature",
    "sensor_3": "T30 - HPC outlet temperature",
    "sensor_7": "P30 - HPC outlet pressure",
    "sensor_11": "Ps30 - HPC outlet static pressure",
    "sensor_9": "Nc - core speed",
    "sensor_14": "NRc - corrected core speed",
    "sensor_12": "phi - fuel flow / Ps30",
}

st.set_page_config(page_title="Engine health monitor", layout="wide")


@st.cache_data
def load_data():
    return load_test_data(), load_test_rul()["RUL"].values


test_df, final_rul = load_data()

st.title("Turbofan engine health monitor")
st.caption(
    "NASA C-MAPSS FD001 test engines (not used for training). "
    "Procurement is simulated: part IDs, stock and supplier are fictional."
)

# ---------------- sidebar ----------------
with st.sidebar:
    api_url = st.text_input("API address", "http://127.0.0.1:8000")
    engine_id = int(st.selectbox("Engine", sorted(test_df["engine_id"].unique())))

    engine = test_df[test_df["engine_id"] == engine_id].sort_values("cycle")
    n = len(engine)
    if n <= 30:
        st.warning("This engine has too little history for a prediction.")
        st.stop()

    cutoff = st.slider("Cycles of history to use", 30, n, n)
    true_rul = int(final_rul[engine_id - 1]) + (n - cutoff)
    st.caption(f"True RUL at this point: {true_rul} cycles "
               "(the model's predictions are capped at 125).")
    run = st.button("Run analysis", type="primary")

# ---------------- run the pipeline ----------------
if run:
    payload = {
        "engine_id": engine_id,
        "readings": engine.iloc[:cutoff][READING_COLS].to_dict("records"),
    }
    try:
        with st.spinner("Predicting and writing the report (can take a minute)..."):
            r = requests.post(f"{api_url}/predict", json=payload, timeout=300)
    except requests.exceptions.RequestException:
        st.error("Cannot reach the API. Is `uvicorn app.api:app` running?")
    else:
        if r.status_code == 200:
            st.session_state["result"] = {
                "engine_id": engine_id, "cutoff": cutoff,
                "data": r.json(), "confirmed": None,
            }
        else:
            st.error(f"API returned {r.status_code}: {r.text[:300]}")

# ---------------- sensor chart ----------------
st.subheader("Sensor history")
sensor = st.selectbox("Sensor", list(SENSOR_LABELS),
                      format_func=lambda s: SENSOR_LABELS[s])
st.line_chart(engine.iloc[:cutoff].set_index("cycle")[sensor])

# ---------------- results ----------------
res = st.session_state.get("result")
if res and res["engine_id"] == engine_id and res["cutoff"] == cutoff:
    d = res["data"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Predicted RUL", f"{d['rul']:.0f} cycles")
    c2.metric("Range (about 80%)", f"{d['ci_low']:.0f} - {d['ci_high']:.0f}")
    c3.metric("Urgency", d["urgency"].upper())
    c4.metric("True RUL", f"{true_rul}")

    st.subheader("Maintenance brief")
    st.markdown(d["report"])

    st.subheader("Parts order (simulated)")
    if d.get("order_draft"):
        draft = d["order_draft"]
        st.table(pd.Series(draft).astype(str).rename("value").to_frame())
        if d["order_issues"]:
            st.warning("Draft problems: " + "; ".join(d["order_issues"]))

        if res["confirmed"]:
            st.success(f"Order #{res['confirmed']} placed (simulated).")
        elif d.get("draft_id"):
            if st.button("Confirm order"):
                cr = requests.post(f"{api_url}/orders/confirm",
                                   json={"draft_id": d["draft_id"]}, timeout=30)
                if cr.status_code == 200:
                    res["confirmed"] = cr.json()["order_id"]
                    st.rerun()
                else:
                    st.error(f"Could not place the order: {cr.text[:200]}")
    else:
        st.info("No order needed: this engine is not flagged as critical.")

# ---------------- order history ----------------
with st.expander("Placed orders (simulated)"):
    try:
        orders = requests.get(f"{api_url}/orders", timeout=10).json()
        if orders:
            st.dataframe(pd.DataFrame(orders))
        else:
            st.write("No orders yet.")
    except requests.exceptions.RequestException:
        st.write("API not reachable.")