# backend/rag/retriever.py

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


def get_context(question: str, embedding_model: str = "BAAI/bge-small-en-v1.5", persist_directory: str = "data/vector_store"):
    embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
    db = Chroma(persist_directory=persist_directory, embedding_function=embeddings)
    retriever = db.as_retriever(search_kwargs={"k": 4})
    docs = retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in docs)
    sources = []
    seen = set()
    for doc in docs:
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", 0) + 1
        key = (source, page)
        if key not in seen:
            seen.add(key)
            sources.append({"file": source.split("/")[-1], "page": page})
    return context, sources