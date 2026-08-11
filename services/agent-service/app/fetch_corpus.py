import requests
import json

def fetch_chembl_assay(chembl_id):
    url = f"https://www.ebi.ac.uk/chembl/api/data/mechanism.json?molecule_chembl_id={chembl_id}"
    resp = requests.get(url)
    return resp.json()

# Pull assay/mechanism text for a curated list of ChEMBL IDs overlapping your Tox21 compounds
# Save as JSON: [{"text": "...", "source": "ChEMBL", "compound_id": "..."}]