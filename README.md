# Exoplanet Habitability Prediction — Render Deployment

This folder contains a Render-ready Flask application using the supplied
`exoplanet_model.pkl` pipeline.

## Files

- `app.py`: Flask backend and `/predict` endpoint.
- `exoplanet_model.pkl`: fitted scikit-learn pipeline.
- `templates/index.html`: public prediction form.
- `static/style.css`: page styling.
- `requirements.txt`: pinned dependencies.
- `Procfile`: Gunicorn startup command.
- `.python-version`: Python runtime selection.

## Important model details

The saved model was serialized with scikit-learn 1.6.1. The dependency
file pins `scikit-learn==1.6.1` to match it.

The six input features and order are:

1. `pl_rade` — Earth radii
2. `pl_bmasse` — Earth masses
3. `pl_dens` — g/cm³
4. `pl_orbper` — days
5. `pl_orbsmax` — AU
6. `st_lum` — same logarithmic representation as the training dataset

The model pipeline includes median imputation and a
HistGradientBoostingClassifier. Do not reorder the features or change
the units/representation.

## Run locally (Windows)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py app.py
```

Open http://127.0.0.1:5000

## Deploy on Render

1. Push the contents of this folder to a GitHub repository.
2. In Render, choose **New +** → **Web Service**.
3. Connect the GitHub repository.
4. Select Python as the runtime/language if prompted.
5. Set the build command to:

   `pip install -r requirements.txt`

6. Set the start command to:

   `gunicorn --bind 0.0.0.0:$PORT app:app`

7. Choose an instance plan and create the service.
8. Wait for the build and deployment to finish, then open the `onrender.com`
   URL shown in the Render dashboard.

## API

`POST /predict`

JSON body:

```json
{
  "pl_rade": 1.0,
  "pl_bmasse": 1.5,
  "pl_dens": 5.0,
  "pl_orbper": 400,
  "pl_orbsmax": 1.0,
  "st_lum": 1.4
}
```

The response includes the predicted class, estimated class-1 probability,
and an explanatory result.

## Scientific limitation

Class 1 means the model predicts the rule-defined potential candidate
class. The probability is a model estimate, not the probability that life
exists. This application does not confirm habitability.

## Notes

- Keep the model file in the repository root, alongside `app.py`.
- Do not commit credentials, API keys, private data, or local virtual
  environments.
- Keep the training and deployment scikit-learn versions compatible.
