import pickle

with open("harm_model.pkl", "rb") as f:
    saved = pickle.load(f)

model = saved["model"]
vectorizer = saved["vectorizer"]

# -----------------------------
# Core Analyzer
# -----------------------------
def harmsense_analyze(text):
    vec = vectorizer.transform([text])
    prob = model.predict_proba(vec)[0]
    risk_score = max(prob)

    signals = []
    category = "General Risk"

    if any(w in text.lower() for w in ["guaranteed", "click", "free", "win"]):
        signals.append("Manipulative Language")
        category = "Financial Scam"

    if any(w in text.lower() for w in ["miracle", "stop medicines", "cure"]):
        signals.append("Unsafe Medical Advice")
        category = "Health Misinformation"

    return {
        "risk_score": round(risk_score, 2),
        "category": category,
        "signals": signals,
        "action": "Escalate" if risk_score >= 0.5 else "Monitor"
    }
