from rdkit import Chem

TOXICOPHORES = {
    # Matches both neutral (N(=O)=O) and charge-separated ([N+](=O)[O-]) nitro forms —
    # RDKit represents nitro groups as charge-separated by default, so both variants matter
    "nitro_aromatic": "[$([NX3](=O)=O),$([NX3+](=O)[O-])]",
    "aromatic_amine": "c[NX3;H2,H1;!$(NC=O)]",
    "diazo": "[CX3]=[NX2+]=[NX1-]",
    "thiourea": "[NX3]C(=[SX1])[NX3]",
    # add more SMARTS patterns from your reference list
}

def check_alerts(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES, could not parse: {smiles}")

    flags = []
    for name, smarts in TOXICOPHORES.items():
        pattern = Chem.MolFromSmarts(smarts)
        if pattern is None:
            # bad SMARTS syntax — fail loudly instead of silently skipping the check
            raise ValueError(f"Invalid SMARTS pattern for '{name}': {smarts}")
        if mol.HasSubstructMatch(pattern):
            flags.append(name)
    return flags