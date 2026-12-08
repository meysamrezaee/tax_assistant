# Tax Assistant

A full-stack Retrieval-Augmented Generation (RAG) chatbot designed to answer tax-related questions using official Canadian tax documents.

<img src="screenshot.png" alt="Tax Assistant chatbot User Interface">

The application combines FastAPI, Next.js, ChromaDB, LangChain, Ollama, and web search to provide grounded responses with source citations. Answers are generated using official Canadian tax documents when available and can fall back to web search when the retrieved documents are insufficient to reliably answer the question.

## Key Highlights

- Full-stack AI application
- Retrieval-Augmented Generation (RAG)
- Local LLM deployment with Ollama
- Vector search with ChromaDB
- PDF ingestion pipeline
- Dynamic model selection
- Source citations and explainability
- Automated RAG evaluation framework
- LLM-as-a-Judge answer quality scoring
- Retrieval performance metrics (Hit Rate & Recall)
- No paid APIs required
- Document retrieval with web search fallback

## Project Structure

```text
tax_assistant/
├── frontend/          → Next.js front-end (chat UI)
│   ├── app/
│   │   ├── page.tsx
│   │   └── layout.tsx
│   └── package.json
├── backend/           → FastAPI back-end
│   ├── model/
│   │   └── llm.py
│   ├── rag/
│   │   ├── ingest.py
│   │   └── retriever.py
│   ├── eval/
│   │   ├── eval.py
│   │   ├── metrics.py
│   │   ├── judge.py
│   │   ├── rag_runner.py
│   │   ├── run_chunk_embedding_experiment.py
│   │   └── eval_dataset.jsonl
│   └── data/
│       ├── pdfs/
│       └── vector_store/
└── README.md
```


## Features

- Tax-focused conversational AI
- Retrieval-Augmented Generation (RAG)
- Local LLM through Ollama
- PDF document ingestion
- Vector search using ChromaDB
- Session-based chat memory
- Dynamic model selection
- Source citations
- Fully local deployment
- No paid API keys required
- Automated RAG evaluation
- LLM-as-a-Judge answer scoring
- Retrieval hit rate measurement
- Retrieval recall measurement
- Evaluation result reporting
- Web search fallback for questions not fully covered by local tax documents


## System Architecture

<img src="tax_assistant_system_architecture_diagram.jpg" alt="Tax Assistant System Architecture" >

The Tax Assistant uses a Retrieval-Augmented Generation (RAG) pipeline to answer tax-related questions using official Canadian tax documents. Documents are processed offline through an ingestion pipeline, embedded into a ChromaDB vector store, and retrieved at query time to provide grounded responses with source citations.

The architecture consists of three primary stages:

- **Ingestion**: Tax PDFs are chunked, embedded, and stored in ChromaDB.
- **Retrieval**: User queries are converted into retrieval requests that fetch relevant document chunks.
- **Generation**: Retrieved context is incorporated into a prompt and sent to a local Ollama-hosted LLM to generate a cited response.


## Tech Stack

| Component | Technology |
|------------|------------|
| Front-End | Next.js, React, TypeScript, Tailwind CSS |
| Back-End | FastAPI (Python) |
| LLM | Ollama (Llama 3, Mistral) |
| Vector Store | ChromaDB |
| RAG Framework | LangChain |
| Embeddings | BAAI/bge-small-en-v1.5 (selected through evaluation) |
| Document Loader | PyPDFLoader |


## Skills Demonstrated

- Retrieval-Augmented Generation (RAG)
- Hybrid RAG (Document Retrieval + Web Search)
- Vector Databases
- Semantic Search
- Large Language Models
- Prompt Engineering
- Full-Stack Development
- FastAPI REST APIs
- React / Next.js
- TypeScript
- Python
- ChromaDB
- LangChain
- Ollama
- RAG Evaluation 
- LLM Evaluation 
- Retrieval Metrics 
- AI System Benchmarking 
- Dataset Construction
- Embedding Model Evaluation
- Chunking Strategy Evaluation
- RAG Experiment Design
- Retrieval Benchmarking
- Hyperparameter Evaluation


## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/meysamrezaee/tax_assistant.git
cd tax_assistant
```


### 2. Create Environment Files

These files contain application configuration used by the front-end and back-end during development. They are not included in the repository and must be created manually.

#### Option 1: Copy the Example Files

```bash
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local
```

#### Option 2: Create Them Manually

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_BACKEND_URL=http://127.0.0.1:8000
```

Create `backend/.env`:

```env
FRONTEND_URL=http://localhost:3000
OLLAMA_URL=http://localhost:11434/api/chat
```

### 3. Start the Back-End (Python + FastAPI)

Navigate to the backend directory and create a virtual environment:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the API:

```bash
uvicorn main:app --reload --port 8000
```

Back-end runs at:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

### 4. Set Up the Front-End (Next.js)

```bash
cd frontend
npm install
npm run dev
```

Front-end runs at:

```text
http://localhost:3000
```

### 5. Install and Configure Ollama

Install Ollama:

```text
https://ollama.com/download
```

Pull the required model:

```bash
ollama pull llama3:instruct
```

Verify Ollama is running:

```bash
ollama list
```

If Ollama is not already running, start the Ollama service:

```bash
ollama serve
```

When the FastAPI backend sends a request, Ollama automatically loads the selected model if it has been downloaded.

The application communicates with Ollama through:

```text
http://localhost:11434
```

and supports dynamic model switching via the `/selectmodel` endpoint.

### 6. Tax Documents

Contains information licensed under the Open Government Licence – Canada.

Source:

```text
https://www.canada.ca/en/revenue-agency/services/forms-publications/publications.html
```

PDF tax documents can be found in:

```text
backend/data/pdfs/
```

### 7. Build the Vector Database

At first setup, and whenever new PDFs are added, generate embeddings and populate the vector store. Run the following command from the backend directory with the Python virtual environment activated:

```bash
python rag/ingest.py
```

This will:

- Load PDFs
- Split documents into chunks
- Generate embeddings 
- Store vectors in ChromaDB

The searchable database will be stored in:

```text
data/vector_store/
```

The production configuration currently uses:

- Chunk Size: 1000
- Embedding Model: BAAI/bge-small-en-v1.5

These values were selected through the automated evaluation framework described below.


## Evaluation Framework

The project includes an automated evaluation pipeline to measure both retrieval quality and answer quality of the RAG system.

### Evaluation Metrics

#### 1. LLM-as-a-Judge

Generated answers are scored against reference answers using a locally hosted LLM.

Scoring scale:

| Score | Meaning |
|---------|---------|
| 5 | Fully correct |
| 4 | Mostly correct |
| 3 | Partially correct |
| 2 | Largely incorrect |
| 1 | Incorrect |

#### 2. Retrieval Hit Rate

Measures whether the retriever successfully returns at least one expected source document.

```text
Hit = True if any expected source is retrieved
```

#### 3. Retrieval Recall

Measures the percentage of expected sources retrieved.
```text
Recall = Retrieved Expected Sources / Total Expected Sources
```
#### 4. Pass Rate

A response is considered a pass when:

```text
Judge Score >= 4
```

### Running the Evaluation

First, make sure Ollama is running. Then, from the backend directory:
```bash
python -m eval.eval
```

### Evaluation Dataset

The evaluation dataset is stored as JSONL:
```text
backend/eval/eval_dataset.jsonl
```

Example:
```json
{
  "question": "What is the GST rate?",
  "answer": "The GST rate is 5%.",
  "expected_sources": [
    {
      "file": "tax_document.pdf",
      "page": 12
    }
  ]
}
```

### Evaluation Output

Results are written to:
```text
backend/eval/eval_results.json
```

The evaluation script generates a summary report:
```bash
========================
RAG EVALUATION REPORT
========================
Questions Evaluated : 6
Average Judge Score : 4.33/5
Pass Rate (>=4)     : 100.0%
Retrieval Hit Rate  : 100.0%
Average Recall      : 91.7%
========================
```

This framework enables systematic measurement of both retrieval effectiveness and answer quality, making it easier to benchmark improvements to the RAG pipeline over time.


### Retrieval Configuration Benchmarking

The project supports automated benchmarking of RAG retrieval configurations.

The benchmarking pipeline evaluates combinations of:

- Chunk size
- Embedding model

Metrics collected include:

- LLM-as-a-Judge score
- Retrieval Hit Rate
- Retrieval Recall

Run the experiment:

```bash
python -m eval.run_chunk_embedding_experiment
```

> **Note:** The `intfloat/e5-base-v2` embedding model requires significantly more memory than the other evaluated models. On systems with limited available RAM, the benchmarking process may be terminated by the operating system during vector store creation or evaluation. If this occurs, remove `intfloat/e5-base-v2` from the `EMBEDDING_MODELS` list in `run_chunk_embedding_experiment.py` and rerun the experiment.


### Selected Retrieval Configuration

A grid search was performed across multiple retrieval configurations by evaluating combinations of:

- Chunk sizes: 500, 1000, 1500
- Embedding models:
  - BAAI/bge-small-en-v1.5
  - sentence-transformers/all-MiniLM-L6-v2
  - intfloat/e5-base-v2

Each configuration was evaluated using LLM-as-a-Judge scoring, Retrieval Hit Rate, and Retrieval Recall.

Based on the evaluation results, the following configuration was selected for production:

- Chunk Size: 1000
- Embedding Model: BAAI/bge-small-en-v1.5

This configuration achieved the strongest overall balance of answer quality, retrieval effectiveness, memory usage, and inference performance.


## Usage

Open the application in your browser:

```text
http://localhost:3000
```

Enter a tax-related question, for example:

```text
What is the current GST rate?
```

### Example Conversation

User:

```text
In Canada, how much of an individual's medical expenses can be claimed on their income tax return for a tax year?
```

User:

```text
Has this changed for the year 2026?
```

User:

```text
What if my spouse paid those expenses instead?
```

The assistant maintains conversational context across multiple turns, retrieves relevant tax documents, and performs web searches when additional information is required to answer follow-up questions.



The system will:

- Retrieve relevant tax document sections
- Evaluate whether the retrieved documents are sufficient
- Perform a web search when additional information is required
- Build a context-aware prompt
- Send the prompt to Ollama
- Return a grounded response with source citations
- Responses maintain chat context throughout the session.

### Current Endpoints

#### Chat

```http
POST /chat
```

Example request:

```json
{
  "prompt": "What is the GST rate?"
}
```

#### Clear Chat History

```http
POST /clearchat
```

#### Select Model

> Available through the front-end before a conversation starts.

```http
POST /selectmodel
```

Example request:

```json
{
  "model": "llama3"
}
```


## Disclaimer

- This application was developed as a software engineering and AI portfolio project to demonstrate Retrieval-Augmented Generation (RAG), document retrieval, and local LLM integration.
- It is not intended to provide professional tax advice. Users should verify all information against official government publications and consult a qualified tax professional when appropriate.
- The author is not responsible for any financial, legal, or tax-related outcomes resulting from the use of this software.


## License

This project is licensed under the MIT License. See the LICENSE file for details.


## Credits

Created by Meysam Rezaee

## Built using:

- FastAPI
- Next.js
- LangChain
- ChromaDB
- Ollama
- Open-source language models