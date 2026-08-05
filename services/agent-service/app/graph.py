from langgraph.graph import StateGraph, END
from typing import TypedDict, List

class ToxState(TypedDict):
    smiles: str
    prediction: dict
    confidence: float
    structural_flags: List[str]
    retrieved_docs: List[str]
    report: str

def predict_node(state: ToxState) -> ToxState:
    # MOCKED — matches real /predict response shape from docs/api-contract.md
    state["prediction"] = {
        "hepatotoxicity": 0.72,
        "mutagenicity": 0.18,
        "cardiotoxicity": 0.09
    }
    state["confidence"] = 0.41
    return state

def structural_node(state: ToxState) -> ToxState:
    from .structural_alerts import check_alerts
    state["structural_flags"] = check_alerts(state["smiles"])
    return state

def needs_retrieval(state: ToxState) -> str:
    if state["confidence"] < 0.6 or len(state["structural_flags"]) > 0:
        return "retrieve"
    return "synthesize"

def retrieve_node(state: ToxState) -> ToxState:
    from .vectorstore import retrieve
    results = retrieve("toxicity structural alert " + " ".join(state["structural_flags"]))
    state["retrieved_docs"] = results["documents"][0]
    return state

def synthesize_node(state: ToxState) -> ToxState:
    pred_summary = ", ".join(f"{k}: {v:.2f}" for k, v in state["prediction"].items())
    state["report"] = f"Predictions — {pred_summary}. Structural flags: {state['structural_flags']}"
    return state

graph = StateGraph(ToxState)
graph.add_node("predict", predict_node)
graph.add_node("structural", structural_node)
graph.add_node("retrieve", retrieve_node)
graph.add_node("synthesize", synthesize_node)

graph.set_entry_point("predict")
graph.add_edge("predict", "structural")
graph.add_conditional_edges("structural", needs_retrieval, {"retrieve": "retrieve", "synthesize": "synthesize"})
graph.add_edge("retrieve", "synthesize")
graph.add_edge("synthesize", END)

app_graph = graph.compile()