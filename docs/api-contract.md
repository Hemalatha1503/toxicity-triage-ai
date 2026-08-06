# API Contract — Prediction Service

## POST /predict
Owned by: Person A

### Notes
`confidence` (0–1) reflects how certain the model is, averaged across all 12 endpoints.
- 1.0 = model is very sure (probabilities near 0 or 1 for most endpoints)
- 0.0 = model is genuinely unsure (probabilities near 0.5, a coin flip)
This is NOT the same as toxicity risk — a compound can have low toxicity risk AND high confidence at the same time.

### Request
{
  "smiles": ["CCO", "c1ccccc1"]
}

### Response
{
  "results": [
    {
      "smiles": "CCO",
      "predictions": {
        "NR-AR": 0.0028,
        "NR-AR-LBD": 0.0077,
        "NR-AhR": 0.0078,
        "NR-Aromatase": 0.0488,
        "NR-ER": 0.1586,
        "NR-ER-LBD": 0.0103,
        "NR-PPAR-gamma": 0.0049,
        "SR-ARE": 0.1014,
        "SR-ATAD5": 0.0035,
        "SR-HSE": 0.0169,
        "SR-MMP": 0.0329,
        "SR-p53": 0.003
      },
      "confidence": 0.0332
    }
  ]
}

## GET /health
### Response
{ "status": "ok" }