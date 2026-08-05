# API Contract — Prediction Service

## POST /predict
Owned by: Person A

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
        "hepatotoxicity": 0.12,
        "mutagenicity": 0.34,
        "cardiotoxicity": 0.08
      },
      "confidence": 0.81
    }
  ]
}

## GET /health
### Response
{ "status": "ok" }