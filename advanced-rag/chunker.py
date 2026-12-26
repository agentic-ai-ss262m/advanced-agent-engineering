def create_chunks(text, source, chunk_size=200, overlap=50):

    words = text.split()
    chunks = []

    start = 0
    chunk_id = 0

    while start < len(words):
        end = start + chunk_size
        chunk_text = " ".join(words[start:end])
        chunks.append({"text": chunk_text, "chunk_id": chunk_id, "source": source})
        start += chunk_size - overlap
        chunk_id += 1

    # print("----Chunks created----")
    # for chunk in chunks:
    #     print(f"{chunk['text']}\n")
    return chunks
