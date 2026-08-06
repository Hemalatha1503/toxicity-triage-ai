from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
import joblib
import numpy as np
from rdkit import Chem
from rdkit.Chem import Descriptors, rdFingerprintGenerator
import os

app = FastAPI(title="Toxicity Prediction Service")

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models", "saved")
TASKS = [
    "NR-AR", "NR-AR-LBD", "NR-AhR", "NR-Aromatase", "NR-ER", "NR-ER-LBD",
    "NR-PPAR-gamma", "SR-ARE", "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53"
]

models = {task: joblib.load(os.path.join(MODEL_DIR, f"{task}.pkl")) for task in TASKS}

morgan_gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)

def featurize(smiles: str):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    desc = [
        Descriptors.MolWt(mol), Descriptors.MolLogP(mol), Descriptors.TPSA(mol),
        Descriptors.NumHDonors(mol), Descriptors.NumHAcceptors(mol), Descriptors.RingCount(mol)
    ]
    fp = morgan_gen.GetFingerprintAsNumPy(mol)
    return np.concatenate([desc, fp]).reshape(1, -1)


class PredictRequest(BaseModel):
    smiles: List[str]

class PredictResult(BaseModel):
    smiles: str
    predictions: Dict[str, float]
    confidence: float

class PredictResponse(BaseModel):
    results: List[PredictResult]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    results = []
    for smi in request.smiles:
        X = featurize(smi)
        if X is None:
            results.append(PredictResult(smiles=smi, predictions={}, confidence=0.0))
            continue

        preds = {}
        certainties = []
        for task, model in models.items():
            prob = model.predict_proba(X)[0][1]
            preds[task] = round(float(prob), 4)
            # certainty: how far the probability is from 0.5 (uncertain midpoint)
            # scaled so 0 = totally uncertain, 1 = totally certain
            certainty = abs(prob - 0.5) * 2
            certainties.append(certainty)

        confidence = round(float(np.mean(certainties)), 4)
        results.append(PredictResult(smiles=smi, predictions=preds, confidence=confidence))

    return PredictResponse(results=results)