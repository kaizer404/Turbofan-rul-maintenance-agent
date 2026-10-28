import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("NVIDIA_API_KEY")
if not api_key:
    raise RuntimeError(
        "NVIDIA_API_KEY not found. Add it to the .env file in the project root."
    )

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=api_key,
)

MODEL = "nvidia/nemotron-3-ultra-550b-a55b"   # use the ID that worked for you

# sensor column -> symbol used in the reference documents
SENSOR_SYMBOLS = {
    "sensor_2": "T24 (LPC outlet temperature)",
    "sensor_3": "T30 (HPC outlet temperature)",
    "sensor_4": "T50 (LPT outlet temperature)",
    "sensor_6": "P15 (bypass-duct pressure)",
    "sensor_7": "P30 (HPC outlet total pressure)",
    "sensor_8": "Nf (fan speed)",
    "sensor_9": "Nc (core speed)",
    "sensor_11": "Ps30 (HPC outlet static pressure)",
    "sensor_12": "phi (fuel flow / Ps30 ratio)",
    "sensor_13": "NRf (corrected fan speed)",
    "sensor_14": "NRc (corrected core speed)",
    "sensor_15": "BPR (bypass ratio)",
    "sensor_17": "htBleed (bleed enthalpy)",
    "sensor_20": "W31 (HPT coolant bleed)",
    "sensor_21": "W32 (LPT coolant bleed)",
}

def _format_changes(sensor_changes):
    lines = []
    for sensor, value in sensor_changes.items():
        symbol = SENSOR_SYMBOLS.get(sensor, sensor)
        direction = "rising" if value > 0 else "falling"
        lines.append(f"- {symbol} ({sensor}): {direction} ({value:+.2f})")
    return "\n".join(lines)

def write_report(rul, confidence, sensor_changes, retrieved_chunk):
    prompt = (
        f"RUL prediction: {rul} cycles (interval: {confidence}).\n\n"
        f"Observed sensor changes vs engine start:\n{_format_changes(sensor_changes)}\n\n"
        f"Reference material (general knowledge, not observations):\n{retrieved_chunk}\n\n"
        "Write a maintenance brief of at most 150 words. Only state sensor "
        "trends that appear in the observed changes above, using the symbols "
        "exactly as given. Use the reference material only to explain causes "
        "and suggest actions. Where an observed trend does not match the "
        "reference failure mode, say so plainly."
        "Do not propose causes or checks that are not supported by the "
        "reference material; if an observed trend is not explained by it, "
        "say it is unexplained and recommend verification. If only some "
        "trends match the reference, describe the match as partial."
    )
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=600,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    return response.choices[0].message.content