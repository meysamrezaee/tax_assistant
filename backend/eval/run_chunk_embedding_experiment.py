# backend/eval/run_chunk_embedding_experiment.py

import json
from pathlib import Path

from rag.ingest import build_vector_store
from eval.rag_runner import generate_response_for_eval
from eval.metrics import (
    retrieval_hit,
    retrieval_recall
)
from eval.judge import judge_answer

DATASET_PATH = Path("eval/eval_dataset.jsonl")
RESULTS_PATH = Path("eval/experiment_results.json")

CHUNK_SIZES = [500, 1000, 1500]

EMBEDDING_MODELS = [
    "BAAI/bge-small-en-v1.5",
    "sentence-transformers/all-MiniLM-L6-v2",
    "intfloat/e5-base-v2"
]

def evaluate_configuration(chunk_size, embedding_model):

    store_path = (
        f"data/experiments/"
        f"{chunk_size}_"
        f"{embedding_model.split('/')[-1]}"
    )

    print("=" * 60)
    print(store_path)

    build_vector_store(
        chunk_size=chunk_size,
        embedding_model=embedding_model,
        persist_directory=store_path
    )

    results = []

    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        for line in f:
            try:
                sample = json.loads(line)
                question = sample["question"]
                expected_answer = sample["answer"]
                expected_sources = sample.get("expected_sources", [])
                output = generate_response_for_eval(
                    question,
                    embedding_model,
                    store_path
                )
            except Exception as e:
                print(f"ERROR during question: {question}")
                print(f"Embedding model: {embedding_model}")
                raise
            generated_answer = output["response"]
            retrieved_sources = output["sources"]
            judge_score = judge_answer(
                question,
                expected_answer,
                generated_answer
            )
            results.append({
                "judge_score": judge_score,
                "retrieval_hit":
                    retrieval_hit(
                        expected_sources,
                        retrieved_sources
                    ),
                "retrieval_recall":
                    retrieval_recall(
                        expected_sources,
                        retrieved_sources
                    )
            })

    total = len(results)

    return {
        "chunk_size": chunk_size,
        "embedding_model": embedding_model,
        "avg_judge_score": sum(r["judge_score"] for r in results) / total,
        "hit_rate": sum(r["retrieval_hit"] for r in results) / total,
        "avg_recall": sum(r["retrieval_recall"] for r in results) / total
    }


def main():
    summary = []
    for chunk_size in CHUNK_SIZES:
        for embedding_model in EMBEDDING_MODELS:
            result = evaluate_configuration(chunk_size, embedding_model)
            print(result)
            summary.append(result)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print("\nFINAL RANKING\n")
    ranked = sorted(
        summary,
        key=lambda x: (
            x["avg_judge_score"],
            x["avg_recall"]
        ),
        reverse=True
    )
    for r in ranked:
        print(
            f"Chunk={r['chunk_size']} | "
            f"{r['embedding_model']} | "
            f"Judge={r['avg_judge_score']:.2f} | "
            f"Recall={r['avg_recall']:.2f} | "
            f"Hit={r['hit_rate']:.2f}"
        )


if __name__ == "__main__":
    main()