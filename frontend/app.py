import streamlit as st
import sys
import os

# Allow importing app_graph from the agent-service package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services", "agent-service"))

from app.graph import app_graph

st.set_page_config(page_title="Toxicity Triage Assistant", layout="centered")
st.title("🧪 Toxicity Triage Assistant")
st.caption("Predict toxicity risk, check structural alerts, and get a literature-grounded explanation.")

example_molecules = {
    "Nitrobenzene (nitro alert)": "c1ccccc1[N+](=O)[O-]",
    "Aniline (aromatic amine alert)": "Nc1ccccc1",
    "Ethanol (clean, low risk)": "CCO",
}

col1, col2 = st.columns([3, 1])
with col1:
    smiles = st.text_input("Enter a SMILES string", value="c1ccccc1[N+](=O)[O-]")
with col2:
    chosen = st.selectbox("Or pick an example", ["—"] + list(example_molecules.keys()))
    if chosen != "—":
        smiles = example_molecules[chosen]

if st.button("Analyze", type="primary"):
    if not smiles.strip():
        st.error("Please enter a SMILES string.")
    else:
        with st.spinner("Running prediction, structural checks, and analysis..."):
            try:
                result = app_graph.invoke({"smiles": smiles})

                st.subheader("Toxicity Predictions")
                st.json(result["prediction"])

                st.subheader("Structural Alerts")
                if result["structural_flags"]:
                    st.warning(", ".join(result["structural_flags"]))
                else:
                    st.success("No structural alerts detected.")

                if result.get("retrieved_docs"):
                    st.subheader("Supporting Literature")
                    for doc in result["retrieved_docs"]:
                        st.markdown(f"- {doc}")

                st.subheader("Summary Report")
                st.write(result["report"])

            except Exception as e:
                st.error(f"Something went wrong: {e}")
                st.info("Check that the prediction service (port 8000) is running.")