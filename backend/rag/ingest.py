# backend/rag/ingest.py

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

import os
import shutil


def build_vector_store(chunk_size: int, embedding_model: str, persist_directory: str):
    documents = []

    pdf_folder = "data/pdfs"

    for filename in os.listdir(pdf_folder):
        if filename.endswith(".pdf"):
            path = os.path.join(pdf_folder, filename)

            loader = PyPDFLoader(path)
            documents.extend(loader.load())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=int(chunk_size * 0.2)
    )

    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name=embedding_model
    )

    if os.path.exists(persist_directory):
        shutil.rmtree(persist_directory)

    Chroma.from_documents(
        chunks,
        embeddings,
        persist_directory=persist_directory
    )

    print(
        f"Built store | "
        f"chunk_size={chunk_size} | "
        f"embedding={embedding_model} | "
        f"chunks={len(chunks)}"
    )

if __name__ == "__main__":
    build_vector_store(
        chunk_size=1000,
        embedding_model="BAAI/bge-small-en-v1.5",
        persist_directory="data/vector_store"
    )