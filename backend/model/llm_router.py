import os
import requests
from dotenv import load_dotenv
from requests.exceptions import (
    ConnectionError,
    Timeout,
    RequestException,
)
from rag.retriever import get_context
from ddgs import DDGS
import json

load_dotenv()

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/chat",
)
OLLAMA_MODEL = "llama3:instruct"
chat_history = []
LOW_SCORE_THRESHOLD = 0.40


def clear_chat_history():
    global chat_history
    chat_history = []


def set_model(model_name: str):
    global OLLAMA_MODEL
    OLLAMA_MODEL = model_name


def get_model():
    return OLLAMA_MODEL


def call_ollama(messages):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
        },
        timeout=180,
    )
    response.raise_for_status()
    data = response.json()
    return data["message"]["content"].strip()


def build_retrieval_query(user_input: str) -> str:
    if len(chat_history) < 3:
        return user_input
    recent_messages = chat_history[-4:]
    retrieval_query = ""
    for message in recent_messages:
        retrieval_query += (
            f"{message['role']}: "
            f"{message['content']}\n"
        )
    return retrieval_query


def rewrite_search_query(
    question: str,
    chat_history: list,
):
    conversation = ""
    # Last few messages are enough
    for message in chat_history[-6:]:
        conversation += (
            f"{message['role']}: "
            f"{message['content']}\n"
        )
    prompt = f"""
You are rewriting a user's question for a search engine.

Given the conversation history and the latest user
question, rewrite the latest question so it is
fully self-contained.

Rules:

- Preserve the original meaning.
- Resolve references such as:
  "this", "that", "it", "they", "those".
- Include important context from the conversation.
- Make the query suitable for a web search.
- Return ONLY the rewritten query.
- Do not explain your reasoning.

Conversation:

{conversation}

Latest Question:

{question}
"""
    rewritten_query = call_ollama(
        [
            {
                "role": "user",
                "content": prompt,
            }
        ]
    )
    print(
        f"Original Query: {question}"
    )
    print(
        f"Rewritten Query: {rewritten_query}"
    )
    return rewritten_query.strip()


def evaluate_rag_answer(
    question: str,
    context: str,
):
    prompt = f"""
You are evaluating whether Canadian tax documents
contain enough information to answer a question.

Question:

{question}

Retrieved Context:

{context}

Return ONLY valid JSON.

Example:

{{
    "needs_web_search": false,
    "reason": "The documents directly answer the question."
}}

Set needs_web_search to true if:

- The question asks about current information.
- The question asks about recent changes.
- The question asks about a specific year that is not
  explicitly covered in the documents.
- The question asks about policy updates.
- The documents do not clearly contain enough evidence.
- You are not confident the answer is fully supported
  by the documents.

Return ONLY JSON.
"""
    result = call_ollama(
        [
            {
                "role": "user",
                "content": prompt,
            }
        ]
    )
    try:
        evaluation = json.loads(result)
        return {
            "needs_web_search": bool(
                evaluation.get(
                    "needs_web_search",
                    True
                )
            ),
            "reason": evaluation.get(
                "reason",
                "No reason provided."
            ),
        }
    except Exception:
        print("\n=== EVALUATION RAW OUTPUT ===")
        print(result)
        print("=============================\n")
        return {
            "needs_web_search": True,
            "reason": "Evaluation parse failure.",
        }
    

def generate_rag_answer(
    question: str,
    context: str,
):
    messages = chat_history.copy()
    messages[-1] = {
        "role": "user",
        "content": f"""
You are a Canadian tax assistant.

Answer using ONLY the supplied tax documents.

If the answer cannot be found in the
documents, clearly state that.

Context:

{context}

Question:

{question}
""",
    }
    return call_ollama(messages)


def web_search(query: str):
    results_text = []
    sources = []
    restricted_query = f"site:canada.ca {query}"
    filtered_results = []
    for attempt in range(2):
        try:
            with DDGS() as ddgs:
                raw_results = list(
                    ddgs.text(
                        restricted_query,
                        max_results=10,
                    )
                )
            filtered_results = []
            for result in raw_results:
                href = result.get("href", "")
                # Ignore DDG redirect URLs
                if not href.startswith("https://"):
                    continue
                # Keep only Canada.ca results
                if "canada.ca" not in href:
                    continue
                filtered_results.append(result)
            if filtered_results:
                break
            print(
                f"Attempt {attempt + 1}: "
                f"no valid Canada.ca URLs found."
            )
        except Exception as e:
            print(
                f"Attempt {attempt + 1} failed: {e}"
            )
    for result in filtered_results:
        href = result["href"]
        display_title = (
            f"canada.ca/.../{result['title']}"
        )
        results_text.append(
            f"Title: {result['title']}\n"
            f"Snippet: {result['body']}\n"
            f"URL: {href}"
        )
        sources.append(
            {
                "title": display_title,
                "location": href,
            }
        )
    return "\n\n".join(results_text), sources



def generate_combined_answer(
    question: str,
    context: str,
    web_results: str,
):
    messages = chat_history.copy()
    messages[-1] = {
        "role": "user",
        "content": f"""
You are a Canadian tax assistant.

Use BOTH sources:

1. Canadian tax documents
2. Web search results

Guidelines:

- Prefer tax documents when they directly answer the question.
- Use web results for newer information, updates, recent changes, and current-year information.
- If the web results contradict the tax documents, explain the difference.
- Use ONLY information present in the tax documents or search results.
- Do not invent facts.

Important:

If no evidence is found, explicitly state:
"I could not verify the information from the supplied sources."

Tax Documents:

{context}

Web Search Results:

{web_results}

Question:

{question}
"""
    }
    return call_ollama(messages)


def generate_response(user_input: str,):
    if not user_input.strip():
        raise ValueError("Prompt cannot be empty")
    global chat_history
    chat_history.append(
        {
            "role": "user",
            "content": user_input,
        }
    )
    retrieval_query = build_retrieval_query(user_input)
    context, sources, max_score, avg_score = get_context(retrieval_query)
    use_web_search = False
    print(
        f"Score={max_score:.3f} "
        f"Avg={avg_score:.3f} "
        f"Web={use_web_search}"
    )
    if max_score < LOW_SCORE_THRESHOLD:
        use_web_search = True
    else:
        evaluation = evaluate_rag_answer(
            question=user_input,
            context=context,
        )
        print(
            f"Web search needed: "
            f"{evaluation['needs_web_search']}"
        )
        print(
            f"Reason: "
            f"{evaluation['reason']}"
        )
        if evaluation["needs_web_search"]:
            use_web_search = True
    if use_web_search:
        search_query = rewrite_search_query(
            user_input,
            chat_history,
        )
        print(f"Search Query: {search_query}")
        web_results, web_sources = web_search(
            search_query
        )
        print("\n=== WEB RESULTS ===")
        print(web_results[:1500])
        print("===================\n")
        if not web_results.strip():
            print("No web results found.")
            bot_reply = generate_rag_answer(
                user_input,
                context,
            )
            returned_sources = sources
        else:
            bot_reply = generate_combined_answer(
                user_input,
                context,
                web_results,
            )
            returned_sources = (
                sources + web_sources
            )
    else:
        bot_reply = generate_rag_answer(
            user_input,
            context,
        )
        returned_sources = sources
    chat_history.append(
        {
            "role": "assistant",
            "content": bot_reply,
        }
    )
    return {
        "response": bot_reply,
        "sources": returned_sources,
    }
