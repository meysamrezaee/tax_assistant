import requests
import re

OLLAMA_URL = "http://localhost:11434/api/chat"

# LLM-as-a-judge evaluation
def judge_answer(question, expected_answer, generated_answer):
    prompt = f"""
You are evaluating a tax question answering system.

Question:
{question}

Reference Answer:
{expected_answer}

Candidate Answer:
{generated_answer}

Score factual correctness:

5 = fully correct
4 = mostly correct
3 = partially correct
2 = largely incorrect
1 = incorrect

Return ONLY a number from 1 to 5.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": "llama3:instruct",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0
            }
        }
    )

    score = (response.json()["message"]["content"].strip())

    try:
        match = re.search(r"[1-5]", score)
        return int(match.group()) if match else 0
    except:
        return 0