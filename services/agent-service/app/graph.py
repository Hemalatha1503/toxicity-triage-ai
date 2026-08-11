from langgraph.graph import StateGraph, END
from typing import TypedDict, List
import requests
import boto3
import json

class ToxState(TypedDict):
    smiles: str
    prediction: dict
    confidence: float
    structural_flags: List[str]
    retrieved_docs: List[str]
    report: str

def predict_node(state: ToxState) -> ToxState:
    # REAL — calls Person A's prediction service (services/prediction-service)
    resp = requests.post(
        "http://localhost:8000/predict",
        json={"smiles": [state["smiles"]]},
        timeout=10
    )
    resp.raise_for_status()
    result = resp.json()["results"][0]
    state["prediction"] = result["predictions"]
    state["confidence"] = result["confidence"]
    return state

def structural_node(state: ToxState) -> ToxState:
    from .structural_alerts import check_alerts
    state["structural_flags"] = check_alerts(state["smiles"])
    return state

CONFIDENCE_THRESHOLD = 0.6  # TODO: recalibrate — Person A's confidence = mean(predictions), not a certainty score

def needs_retrieval(state: ToxState) -> str:
    if state["confidence"] < CONFIDENCE_THRESHOLD or len(state["structural_flags"]) > 0:
        return "retrieve"
    return "synthesize"

def retrieve_node(state: ToxState) -> ToxState:
    from .vectorstore import retrieve
    results = retrieve("toxicity structural alert " + " ".join(state["structural_flags"]))
    state["retrieved_docs"] = results["documents"][0]
    return state

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

def synthesize_node(state: ToxState) -> ToxState:
    prompt = f"""Given this toxicity prediction: {state['prediction']}
Structural flags: {state['structural_flags']}
Supporting literature: {state.get('retrieved_docs', [])}
Write a short explanation. Only cite the supporting literature provided — do not invent sources."""

    response = bedrock.invoke_model(
        modelId="amazon.nova-lite-v1:0",
        body=json.dumps({
            "schemaVersion": "messages-v1",
            "messages": [
                {"role": "user", "content": [{"text": prompt}]}
            ],
            "inferenceConfig": {"maxTokens": 500, "temperature": 0.5}
        })
    )
    result = json.loads(response['body'].read())
    state["report"] = result["output"]["message"]["content"][0]["text"]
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