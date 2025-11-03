import joblib
from pathlib import Path
import numpy as np
MODEL_PATH = Path(__file__).resolve().parent / "models" / "lightgbm_model.joblib"
def _load_model():
    if not MODEL_PATH.exists():
        return None, None
    obj = joblib.load(MODEL_PATH)
    if isinstance(obj, dict):
        model = obj.get("model")
        scaler = obj.get("scaler")
    else:
        model = obj
        scaler = None
    return model, scaler
_MODEL, _SCALER = _load_model()
def predict_from_records(records):
    if not records:
        return {"timeseries": [], "avg_risk": 0.0, "severity": "Low"}
    X = []
    for r in records:
        rf = float(r.get("rainfall", 0.0))
        nd = float(r.get("ndvi", 0.5))
        sm = float(r.get("soil_moisture", 0.0))
        X.append([rf, nd, sm])
    X = np.array(X, dtype=float)
    model, scaler = _MODEL, _SCALER
    preds = None
    if model is not None:
        X_in = scaler.transform(X) if scaler is not None else X
        try:
            preds = model.predict(X_in)
        except Exception:
            preds = None
    timeseries = []
    if preds is None:
        for r in records:
            rf = float(r.get("rainfall", 0.0))
            nd = float(r.get("ndvi", 0.5))
            sm = float(r.get("soil_moisture", 0.0))
            risk = (0.5 * (rf / 100.0) + 0.3 * (sm / 100.0) + 0.2 * (1.0 - nd)) * 100.0
            timeseries.append({**r, "risk_index": round(float(risk), 2)})
    else:
        for r, p in zip(records, preds):
            timeseries.append({**r, "risk_index": round(float(p), 2)})
    avg_risk = float(np.mean([t["risk_index"] for t in timeseries])) if timeseries else 0.0
    if avg_risk > 70:
        severity = "Extreme"
    elif avg_risk > 40:
        severity = "High"
    elif avg_risk > 25:
        severity = "Moderate"
    else:
        severity = "Low"
    return {"timeseries": timeseries, "avg_risk": round(avg_risk, 2), "severity": severity}
