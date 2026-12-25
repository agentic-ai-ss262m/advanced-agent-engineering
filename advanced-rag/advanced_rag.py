from chroma_store import add_chunks
from chroma_store import search as chroma_search
from chunker import create_chunks
from embeddings import create_embedding, embed_chunks
from reranker import rerank
from retriever import keyword_score


def build_rag(text, source):

    # chunker function
    chunks = create_chunks(text, source=source, chunk_size=200, overlap=50)

    # embeddings function
    embedded_chunks = embed_chunks(chunks)

    # chroma_store function
    add_chunks(embedded_chunks)

    return embedded_chunks


# This function is using chroma db search function which also returns distance
def retrieve(query, top_k=5):

    # embeddings function
    query_embedding = create_embedding(query)

    # chrome_store function
    semantic_results = chroma_search(query_embedding, top_k=top_k)

    candidates = []

    documents = semantic_results["documents"][0]

    metadatas = semantic_results["metadatas"][0]

    # It tells the distance between query embedding and the document embedding
    # If distance is less, then likely query embedding inside the document embedding is more
    # If distance is more then it is opposite of if distance is less
    distances = semantic_results["distances"][0]

    for i in range(len(documents)):
        text = documents[i]

        metadata = metadatas[i]

        distance = distances[i]

        semantic = 1 / (1 + distance)

        keyword = keyword_score(query, text)

        combined = 0.7 * semantic + 0.3 * keyword

        candidates.append(
            {
                "text": text,
                "source": metadata["source"],
                "chunk_id": metadata["chunk_id"],
                "semantic_score": semantic,
                "keyword_score": keyword,
                "combined_score": combined,
            }
        )

    candidates.sort(key=lambda item: item["combined_score"], reverse=True)

    candidates = candidates[:top_k]
    print("\nRetrieved Sources Candidates:")

    for candidate in candidates:
        print(f"- {candidate['source']} (chunk {candidate['chunk_id']})")

    return rerank(query, candidates, top_k=3)
