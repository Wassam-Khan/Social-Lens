# utils/helpers.py
import json
from pathlib import Path
from datetime import datetime
import numpy as np
import pandas as pd

SNAPSHOT_PATH = Path("assets/snapshots.json")


def _convert_json_safe(obj):
    """
    Recursively convert NumPy, pandas, or datetime objects into
    JSON-serializable Python types.
    """
    if isinstance(obj, (np.integer,)):
        return int(obj)
    elif isinstance(obj, (np.floating,)):
        return float(obj)
    elif isinstance(obj, (np.bool_)):
        return bool(obj)
    elif isinstance(obj, (datetime, pd.Timestamp)):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {k: _convert_json_safe(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_convert_json_safe(v) for v in obj]
    else:
        return obj


def save_snapshot(summary, df=None, platform="instagram"):
    """
    Save a lightweight snapshot: timestamp + summary metrics + optional small sample of df.
    Appends to assets/snapshots.json.
    """
    payload = {
        "timestamp": datetime.utcnow().isoformat(),
        "platform": platform,
        "summary": _convert_json_safe(summary)
    }

    if df is not None:
        try:
            sample_df = df.tail(5).to_dict(orient="records")
            payload["sample_posts"] = _convert_json_safe(sample_df)
        except Exception:
            payload["sample_posts"] = []

    # Load previous snapshots
    all_snapshots = []
    if SNAPSHOT_PATH.exists():
        try:
            with open(SNAPSHOT_PATH, "r", encoding="utf-8") as f:
                all_snapshots = json.load(f)
        except Exception:
            all_snapshots = []

    # Append and save
    all_snapshots.append(payload)
    with open(SNAPSHOT_PATH, "w", encoding="utf-8") as f:
        json.dump(all_snapshots, f, indent=2)

    return payload


def load_snapshots(limit=50):
    """
    Load last `limit` snapshots (most recent last).
    """
    if not SNAPSHOT_PATH.exists():
        return []
    try:
        with open(SNAPSHOT_PATH, "r", encoding="utf-8") as f:
            all_snapshots = json.load(f)
        return all_snapshots[-limit:]
    except Exception:
        return []
