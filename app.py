from pathlib import Path
import os

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "exoplanet_model.pkl"

FEATURES = [
    "pl_rade",
    "pl_bmasse",
    "pl_dens",
    "pl_orbper",
    "pl_orbsmax",
    "st_lum",
]

app = Flask(__name__)

# Load the fitted preprocessing + ML pipeline once when the server starts.
model = joblib.load(MODEL_PATH)


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/predict")
def predict():
    try:
        data = request.get_json(silent=True)
        if data is None:
            data = request.form

        values = [float(data[name]) for name in FEATURES]

        if not np.isfinite(values).all():
            return jsonify({"error": "All inputs must be finite numbers."}), 400

        # The first five features represent positive physical measurements.
        if any(value <= 0 for value in values[:5]):
            return jsonify({
                "error": "Planet radius, mass, density, orbital period and semi-major axis must be greater than zero."
            }), 400

        # Keep the exact feature names and order used during model training.
        input_df = pd.DataFrame([values], columns=FEATURES)

        prediction = int(model.predict(input_df)[0])
        probability = float(model.predict_proba(input_df)[0][1])

        return jsonify({
            "prediction": prediction,
            "probability": round(probability, 4),
            "probability_percent": round(probability * 100, 2),
            "result": (
                "Potential habitable-zone candidate"
                if prediction == 1
                else "Outside predicted candidate class"
            ),
            "notice": (
                "This is a model prediction based on a rule-defined "
                "candidate label. It does not confirm habitability or life."
            ),
        })

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Provide valid numeric values for all six features."
        }), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({
            "error": "Prediction failed. Please check the inputs or contact the project owner."
        }), 500


if __name__ == "__main__":
    # Local development only. Render runs the app with Gunicorn.
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
    )
