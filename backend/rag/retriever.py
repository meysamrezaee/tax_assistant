# backend/rag/retriever.py

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
PERSIST_DIRECTORY = "data/vector_store"


# Load once at application startup
embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

db = Chroma(
    persist_directory=PERSIST_DIRECTORY,
    embedding_function=embeddings,
)


def get_context(question: str):

    results = db.similarity_search_with_relevance_scores(
        question,
        k=4,
    )

    docs = [doc for doc, _score in results]

    context = "\n\n".join(doc.page_content for doc in docs)

    sources = []
    seen = set()

    for doc in docs:

        source = doc.metadata.get("source", "Unknown")

        page = doc.metadata.get("page", 0) + 1

        key = (source, page)

        if key not in seen:

            seen.add(key)

            sources.append(
                {
                    "title": source.split("/")[-1],
                    "location": f"Page {page}",
                }
            )

    scores = [score for _, score in results]

    max_score = max(scores) if scores else 0.0

    avg_score = sum(scores) / len(scores) if scores else 0.0

    return (
        context,
        sources,
        max_score,
        avg_score,
    )
