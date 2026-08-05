from sentence_transformers import SentenceTransformer
import chromadb
import json
import os

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Create/load Chroma database
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("toxicology_corpus")


def build_index():
    """Builds the Chroma vector database from corpus.json."""

    with open("corpus/corpus.json", "r", encoding="utf-8") as f:
        docs = json.load(f)

    # Clear existing collection so duplicate IDs don't occur
    try:
        collection.delete(ids=collection.get()["ids"])
    except Exception:
        pass

    documents = []
    embeddings = []
    metadatas = []
    ids = []

    for i, d in enumerate(docs):
        text = d.get("text")

        # If text doesn't exist, construct it automatically
        if not text:
            text = (
                f"{d.get('name', '')}. "
                f"Risk: {d.get('risk', '')}. "
                f"{d.get('description', '')}"
            )

        documents.append(text)

        metadatas.append(
            {
                "id": d.get("id"),
                "name": d.get("name", ""),
                "risk": d.get("risk", ""),
                "smarts": d.get("smarts", ""),
                "source": d.get("source", "Manual Toxicophore Reference")
            }
        )

        ids.append(str(i))

    embeddings = model.encode(documents)

    collection.add(
        embeddings=embeddings.tolist(),
        documents=documents,
        metadatas=metadatas,
        ids=ids,
    )

    print(f"Indexed {len(documents)} documents.")


def retrieve(query, k=3):
    """Retrieve the top-k most relevant documents."""

    q_emb = model.encode([query])

    results = collection.query(
        query_embeddings=q_emb.tolist(),
        n_results=k,
    )

    return results


if __name__ == "__main__":
    build_index()

    print("\nExample Retrieval:\n")

    results = retrieve("hepatotoxicity structural alerts")

    print(results)