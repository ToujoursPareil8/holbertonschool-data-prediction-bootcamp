"""API Jurassic Wait : prédiction des temps d'attente et journalisation dans MongoDB."""
import logging
import math
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from pymongo import MongoClient
from pymongo.errors import PyMongoError

BASE_DIR = Path(__file__).resolve().parent
# Variables déjà définies dans l'environnement (ex. Docker) prioritaires sur le .env local.
load_dotenv(BASE_DIR.parent / ".env")

MODEL_PATH = BASE_DIR / "assets" / "jurassic_model.joblib"
MONGO_DB = os.getenv("MONGO_DB", "jurassic_park")
LOGS_COLLECTION = "prediction_logs"
ATTRACTIONS = ["t_rex_escape", "raptor_river", "jurassic_safari"]

logger = logging.getLogger("jurassic_wait")


class PredictionRequest(BaseModel):
    # Contrat strict : tout champ supplémentaire est rejeté (422).
    model_config = ConfigDict(extra="forbid")

    day_of_week: Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    hour: int = Field(ge=9, le=20)
    weather: Literal["Sunny", "Cloudy", "Rainy", "Storm"]
    is_school_holiday: Literal[0, 1]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Le modèle est chargé une seule fois, au démarrage (artefact local de confiance).
    # En cas d'échec, le service démarre mais reste « non prêt » : /health et /predict renvoient 503.
    try:
        app.state.artefact = joblib.load(MODEL_PATH)
    except Exception as error:
        app.state.artefact = None
        logger.error("Chargement du modèle impossible (%s) : %s: %s", MODEL_PATH, type(error).__name__, error)
    # MongoClient se connecte paresseusement : l'API démarre même si MongoDB est indisponible.
    mongo_uri = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
    app.state.mongo = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
    yield
    app.state.mongo.close()


app = FastAPI(title="Jurassic Wait", lifespan=lifespan)

# CORS : origines explicites du frontend (jamais "*"). Dev local Vite par défaut ;
# en déploiement, définir CORS_ORIGINS="https://mon-site.example,..." (liste séparée par des virgules).
DEFAULT_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def get_logs_collection(request: Request):
    return request.app.state.mongo[MONGO_DB][LOGS_COLLECTION]


MODEL_UNAVAILABLE = "Service temporairement indisponible : le modèle n'est pas disponible."


@app.get("/health")
def health(request: Request):
    artefact = request.app.state.artefact
    if artefact is None:
        # Pas de faux « ok » si le modèle n'a pas pu être chargé.
        raise HTTPException(status_code=503, detail=MODEL_UNAVAILABLE)
    return {"status": "ok", "model_version": artefact["model_version"]}


@app.post("/predict")
def predict(conditions: PredictionRequest, request: Request, logs=Depends(get_logs_collection)):
    artefact = request.app.state.artefact
    if artefact is None:
        raise HTTPException(status_code=503, detail=MODEL_UNAVAILABLE)

    try:
        # Schéma et ordre des colonnes exactement ceux de l'entraînement ; l'encodage reste dans le pipeline.
        rows = pd.DataFrame(
            [{"attraction_id": a, **conditions.model_dump()} for a in ATTRACTIONS]
        )[list(artefact["feature_columns"])]
        waits = [float(w) for w in artefact["pipeline"].predict(rows)]
        if not all(math.isfinite(w) and w >= 0 for w in waits):
            raise ValueError("durée non valide produite par le modèle")
    except Exception as error:
        logger.error("Échec de prédiction : %s: %s", type(error).__name__, error)
        raise HTTPException(status_code=503, detail=MODEL_UNAVAILABLE)

    predictions = [
        {"attraction_id": a, "predicted_wait_time": round(w, 2)}
        for a, w in zip(ATTRACTIONS, waits)
    ]
    response = {
        "predictions": predictions,
        "model_name": artefact["model_name"],
        "model_version": artefact["model_version"],
    }

    # Journal : aucune donnée personnelle (ni IP, ni en-têtes). Mêmes valeurs que la réponse HTTP.
    document = {
        "input": conditions.model_dump(),
        "predictions": predictions,
        "model_name": response["model_name"],
        "model_version": response["model_version"],
        "timestamp_utc": datetime.now(timezone.utc),
    }
    try:
        logs.insert_one(document)
    except PyMongoError as error:
        # Détail technique côté serveur uniquement ; le client ne reçoit qu'un message générique.
        logger.error("Échec d'écriture dans %s : %s: %s", LOGS_COLLECTION, type(error).__name__, error)
        raise HTTPException(
            status_code=503,
            detail="Service temporairement indisponible : la prédiction n'a pas pu être enregistrée. Réessayez plus tard.",
        )
    return response
