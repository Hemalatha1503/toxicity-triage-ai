# from rdkit import Chem

# TOXICOPHORES = {
#     # Matches both neutral (N(=O)=O) and charge-separated ([N+](=O)[O-]) nitro forms —
#     # RDKit represents nitro groups as charge-separated by default, so both variants matter
#     "nitro_aromatic": "[$([NX3](=O)=O),$([NX3+](=O)[O-])]",
#     "aromatic_amine": "c[NX3;H2,H1;!$(NC=O)]",
#     "diazo": "[CX3]=[NX2+]=[NX1-]",
#     "thiourea": "[NX3]C(=[SX1])[NX3]",
#     # add more SMARTS patterns from your reference list
# }

# def check_alerts(smiles):
#     mol = Chem.MolFromSmiles(smiles)
#     if mol is None:
#         raise ValueError(f"Invalid SMILES, could not parse: {smiles}")

#     flags = []
#     for name, smarts in TOXICOPHORES.items():
#         pattern = Chem.MolFromSmarts(smarts)
#         if pattern is None:
#             # bad SMARTS syntax — fail loudly instead of silently skipping the check
#             raise ValueError(f"Invalid SMARTS pattern for '{name}': {smarts}")
#         if mol.HasSubstructMatch(pattern):
#             flags.append(name)
#     return flags






import json
from pathlib import Path
from rdkit import Chem

# Load toxicophore definitions from the same corpus used for retrieval —
# single source of truth, so structural checks and RAG corpus never drift apart
CORPUS_PATH = Path(__file__).parent.parent / "corpus" / "corpus.json"

def _load_toxicophores():
    with open(CORPUS_PATH) as f:
        entries = json.load(f)

    toxicophores = {}
    for entry in entries:
        # normalize name into a flag-friendly key, e.g. "Aromatic Amine" -> "aromatic_amine"
        key = entry["name"].strip().lower().replace(" ", "_").replace(",", "")
        toxicophores[key] = entry["smarts"]
    return toxicophores

TOXICOPHORES = _load_toxicophores()


def check_alerts(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES, could not parse: {smiles}")

    flags = []
    for name, smarts in TOXICOPHORES.items():
        pattern = Chem.MolFromSmarts(smarts)
        if pattern is None:
            # bad SMARTS syntax in the corpus — fail loudly instead of silently skipping
            raise ValueError(f"Invalid SMARTS pattern for '{name}': {smarts}")
        if mol.HasSubstructMatch(pattern):
            flags.append(name)
    return flags