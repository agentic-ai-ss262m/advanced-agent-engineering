# Advanced RAG data flow

## End-to-end flow

```mermaid
flowchart TD
    A["documents/python.txt: str"] --> B["main()"]
    B --> C["build_rag(text, source)"]
    C --> D["create_chunks(...)"]
    D --> E["list[Chunk]"]
    E --> F["embed_chunks(chunks)"]
    F --> G["list[EmbeddedChunk]"]
    G --> H["add_chunks(embedded_chunks)"]
    H --> I[("ChromaDB documents collection")]
    G --> J["build_rag returns embedded chunks"]

    K["User query: str"] --> L["retrieve(query, top_k=5)"]
    L --> M["create_embedding(query)"]
    M --> N["ChromaDB search(query_embedding, top_k)"]
    I --> N
    N --> O["Chroma result: nested documents, metadata, distances"]
    O --> P["semantic + keyword scoring; sort and trim to top_k"]
    P --> Q["rerank(query, candidates, top_k=3)"]
    Q --> R["list[RankedCandidate]"]
    R --> S["generate_answer(query, results)"]
    K --> S
    S --> T["answer: str"]
    T --> B

    U["Optional evaluation input"] --> V["evaluate_retrieval(results, expected_chunk_id)"]
    R --> V
    V --> W["bool"]
```

The primary runtime path is `main() -> build_rag() -> retrieve() -> generate_answer()`.
`semantic_search()` and `hybrid_search()` in `retriever.py` are separate in-memory
alternatives and are not called by `main()`.

## Data structures

### Chunk

Produced by `create_chunks()`:

```python
{
    "text": str,
    "chunk_id": int,  # zero-based within this source
    "source": str,
}
```

### EmbeddedChunk

Produced by `embed_chunks()` and returned by `build_rag()`:

```python
{
    "text": str,
    "source": str,
    "chunk_id": int,
    "embedding": list[float],
}
```

The same text, embedding, and identity are stored in ChromaDB. Chroma IDs are
`"{source}_{chunk_id}"`; metadata contains `source` and `chunk_id`.

### Chroma search result

`chroma_store.search()` calls `collection.query()`. `retrieve()` reads the
first result group from these fields:

```python
{
    "documents": list[list[str]],
    "metadatas": list[list[dict[str, str | int]]],
    "distances": list[list[float]],
    # ChromaDB also returns IDs and may return additional fields.
}
```

### Retrieval candidate / ranked candidate

`retrieve()` creates candidates and `rerank()` adds `rerank_score`:

```python
{
    "text": str,
    "source": str,
    "chunk_id": int,
    "semantic_score": float,  # 1 / (1 + Chroma distance)
    "keyword_score": float,   # fraction of query words found in text
    "combined_score": float,  # 0.7 * semantic + 0.3 * keyword
    "rerank_score": float,    # added by rerank(), score from 0 to 100
}
```

`retrieve()` returns at most three ranked candidates by default, regardless of
its `top_k` argument; `top_k` controls the Chroma fetch and pre-rerank trim.

## Function-by-function contracts

| Function | Input | Output / side effect | Data flow |
|---|---|---|---|
| `main()` (`main.py`) | None; reads `documents/python.txt`, then accepts query strings from stdin | Prints progress, source ranks, and answer; exits on `exit` or `quit` | Reads document -> indexes it once -> loops over query/retrieval/generation |
| `build_rag(text, source)` (`advanced_rag.py`) | `text: str`, `source: str` | `list[EmbeddedChunk]`; upserts chunks into ChromaDB | `create_chunks` -> `embed_chunks` -> `add_chunks` |
| `create_chunks(text, source, chunk_size=200, overlap=50)` (`chunker.py`) | Text, source name, chunking parameters | `list[Chunk]` | Splits on whitespace; each chunk carries text, sequential ID, and source |
| `create_embedding(text)` (`embeddings.py`) | `text: str` | `list[float]` | Sends text to the configured embeddings model; returns the first embedding |
| `embed_chunks(chunks)` (`embeddings.py`) | `list[Chunk]` | `list[EmbeddedChunk]` | Embeds each chunk's text and copies its source and ID |
| `add_chunks(chunks)` (`chroma_store.py`) | `list[EmbeddedChunk]` | `None`; persists/upserts records | Builds parallel IDs, documents, embeddings, and metadata arrays for Chroma |
| `search(query_embedding, top_k=5)` (`chroma_store.py`) | `list[float]`, result limit | ChromaDB query result dictionary | Queries the persistent `documents` collection |
| `retrieve(query, top_k=5)` (`advanced_rag.py`) | `query: str`, result limit | `list[RankedCandidate]` | Embeds query -> Chroma search -> scores results -> sorts/trims -> reranks top 3 |
| `keyword_score(query, text)` (`retriever.py`) | Query and document text strings | `float` in `[0, 1]` (0 for an empty query) | Computes set overlap of lowercased whitespace-separated words, divided by unique query-word count |
| `rerank(query, candidates, top_k=3)` (`reranker.py`) | Query string and list of candidate dictionaries | Sorted/truncated list of candidate dictionaries with `rerank_score` | Requests an LLM relevance score per candidate; non-numeric response is assigned `0` |
| `generate_answer(query, results)` (`generator.py`) | Query string and list of result dictionaries containing `text` | Answer string | Joins result text into context and asks the chat model to answer only from that context |
| `cosine_similarity(vector1, vector2)` (`retriever.py`) | Two numeric vectors | `float` | Converts vectors to NumPy arrays and computes cosine similarity |
| `semantic_search(query, chunks, top_k=5)` (`retriever.py`) | Query string and `list[EmbeddedChunk]` | Intended: top `list[dict]` with semantic scores | Embeds query, computes cosine similarity per chunk, sorts and trims |
| `hybrid_search(query, chunks, top_k=5, semantic_weight=0.7, keyword_weight=0.3)` (`retriever.py`) | Query string, `list[EmbeddedChunk]`, limits and score weights | Intended: top `list[dict]` with semantic, keyword, and combined scores | Embeds query, scores each chunk, sorts by weighted score, and trims |
| `evaluate_retrieval(results, expected_chunk_id)` (`evaluation.py`) | Sequence of result dictionaries and expected chunk ID | `bool` | Returns whether any result's `chunk_id` matches the expected ID |

## Standalone retrieval function notes

The in-memory helpers in `retriever.py` are not part of the `main.py` flow. As
currently written:

- `semantic_search()` stores the score under `"sematic_score"` but sorts by
  `"semantic_score"`, so sorting raises `KeyError`.
- `hybrid_search()` passes `query_embedding` (a list of floats) to
  `keyword_score()`, which expects a query string and calls `.lower()`. This
  raises `AttributeError`.

These are implementation issues in the optional functions; the flow above
describes the active Chroma-backed path separately.
