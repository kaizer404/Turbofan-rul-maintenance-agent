import torch
import faiss
import pickle
from pathlib import Path
from sentence_transformers import SentenceTransformer, CrossEncoder

INDEX_PATH = Path(__file__).parent / "vectorstore" / "index.faiss"
CHUNKS_PATH = Path(__file__).parent / "vectorstore" / "chunks.pkl"

class Retriever:
    def __init__(self, device="cuda"):
        self.embed_model = SentenceTransformer(
            "nvidia/llama-nemotron-embed-1b-v2",
            trust_remote_code=True,
            device=device,
            model_kwargs={"torch_dtype": torch.float16},
        )
        torch.cuda.empty_cache()

        self.reranker = CrossEncoder(
            "nvidia/llama-nemotron-rerank-1b-v2",
            trust_remote_code=True,
            device=device,
            automodel_args={"torch_dtype": torch.float16},
        )

        self.index = faiss.read_index(str(INDEX_PATH))
        with open(CHUNKS_PATH, "rb") as f:
            self.chunks = pickle.load(f)

    @torch.no_grad()
    def query(self, text, k=5, final_k=2):
        embedding = self.embed_model.encode([text], convert_to_numpy=True).astype("float32")
        _, indices = self.index.search(embedding, k)
        candidates = [self.chunks[i] for i in indices[0]]

        pairs = [(text, c["text"]) for c in candidates]
        scores = self.reranker.predict(pairs, batch_size=4)

        ranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)
        return [c for c, _ in ranked[:final_k]]