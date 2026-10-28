from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss
import pickle

CORPUS_DIR = Path(__file__).parent / "corpus"
INDEX_PATH = Path(__file__).parent / "vectorstore" / "index.faiss"
CHUNKS_PATH = Path(__file__).parent / "vectorstore" / "chunks.pkl"

def chunk_markdown(text):
    return [p.strip() for p in text.split("\n\n") if p.strip()]

def build_index():
    model = SentenceTransformer(
    "nvidia/llama-nemotron-embed-1b-v2",
    trust_remote_code=True,
    device="cuda"
)
    chunks = []

    for file in CORPUS_DIR.glob("*.md"):
        text = file.read_text(encoding="utf-8")
        for chunk in chunk_markdown(text):
            chunks.append({"text": chunk, "source": file.name})

    embeddings = model.encode([c["text"] for c in chunks], convert_to_numpy=True)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    INDEX_PATH.parent.mkdir(exist_ok=True)
    faiss.write_index(index, str(INDEX_PATH))
    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(chunks, f)

    print(f"Indexed {len(chunks)} chunks")

if __name__ == "__main__":
    build_index()