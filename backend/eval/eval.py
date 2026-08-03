# backend/eval/eval.py

import json
from pathlib import Path

from model.llm import generate_response, clear_chat_history
from eval.metrics import (retrieval_hit, retrieval_recall)
from eval.judge import judge_answer

DATASET_PATH = Path("eval/eval_dataset.jsonl")
RESULTS_PATH = Path("eval/eval_results.json")

def main():
    # For each test, get the result from the RAG system, and then compare to what is expected
    results = []
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            sample = json.loads(line)
            question = sample["question"]
            expected_answer = sample["answer"]
            expected_sources = sample.get("expected_sources", [])
            print(f"[{line_number}] Evaluating: {question}")
            try:
                clear_chat_history()
                output = generate_response(question)
                generated_answer = output["response"]
                retrieved_sources = output["sources"]
                # LLM as a judge, retrieves a score between 1 and 5
                judge_score = judge_answer(question=question, expected_answer=expected_answer,
                    generated_answer=generated_answer)
                # Did the retriever find at least one correct source?
                hit = retrieval_hit(expected_sources, retrieved_sources)
                # What percentage of expected sources were found?
                recall = retrieval_recall(expected_sources, retrieved_sources)
                results.append({
                    "question": question,
                    "expected_answer": expected_answer,
                    "generated_answer": generated_answer,
                    "expected_sources": expected_sources,
                    "retrieved_sources": retrieved_sources,
                    "judge_score": judge_score,
                    "retrieval_hit": hit,
                    "retrieval_recall": recall
                })
            except Exception as e:
                print(f"\nError evaluating question:\n{question}")
                print(f"Exception type: {type(e).__name__}")
                print(f"Exception: {e}")
                import traceback
                traceback.print_exc()
                results.append({"question": question, "error": str(e)})
    # Calculate average values to print a performance report
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    # Average answer quality judged by an LLM 
    successful_results = [r for r in results if "judge_score" in r]
    if not successful_results:
        print("\nNo successful evaluations.")
        return
    total = len(successful_results)
    avg_judge_score = (sum(r["judge_score"] for r in successful_results) / total)
    # Percentage of questions where at least one correct source was found
    hit_rate = (sum(1 for r in successful_results if r["retrieval_hit"]) / total)
    # Average percentage of expected sources retrieved
    avg_recall = (sum(r["retrieval_recall"] for r in successful_results) / total)
    # pass if judge_score >= 4
    pass_rate = (sum(1 for r in successful_results if r["judge_score"] >= 4) / total)

    print("\n========================")
    print("RAG EVALUATION REPORT")
    print("========================")
    print(f"Questions Evaluated : {total}")
    print(f"Average Judge Score : {avg_judge_score:.2f}/5")
    print(f"Pass Rate (>=4)     : {pass_rate:.1%}")
    print(f"Retrieval Hit Rate  : {hit_rate:.1%}")
    print(f"Average Recall      : {avg_recall:.1%}")
    print("========================")
    print(f"Detailed results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    main()