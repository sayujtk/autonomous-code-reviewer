# Autonomous Code Review Architecture

A production-ready, asynchronous multi-agent system that analyzes code for security vulnerabilities and architectural complexity. 

Built with **FastAPI**, **LangGraph**, **Groq (Llama 3.3)**, **Redis**, **Celery**, and **PostgreSQL**, this backend is designed to handle slow LLM inference times at scale without blocking upstream web servers.

## 🚀 Features

* **Asynchronous Task Queue:** Utilizes Redis as a message broker and Celery workers to completely decouple LLM processing from API response times, preventing timeouts and rate-limiting under heavy load.
* **Parallel AI Orchestration:** Uses LangGraph to concurrently run specialized sub-agents:
  * 🐛 **Bug Hunter Agent:** Detects syntax, logic, and security vulnerabilities.
  * 🏗️ **Architect Agent:** Analyzes cyclomatic complexity, readability, and DRY principles.
* **Structured Outputs:** Enforces strict JSON responses using Pydantic schemas, eliminating LLM "hallucination drift" and unstructured text dumping.
* **Persistent Storage:** Saves all review sessions, raw code inputs, and agent execution payloads in PostgreSQL via SQLAlchemy.

## 🛠️ Tech Stack

* **API:** Python, FastAPI
* **AI Engine:** LangGraph, Langchain, Groq API (Llama-3.3-70b-versatile)
* **Message Broker / Queue:** Redis, Celery
* **Database:** PostgreSQL, SQLAlchemy (ORM)
* **Infrastructure:** Docker, Docker Compose

## 📂 Folder Structure

```text
autonomous-code-reviewer/
├── src/
│   ├── agents/
│   │   └── graph.py          # LangGraph parallel agent orchestration
│   ├── api/
│   │   └── main.py           # FastAPI routes & endpoints
│   ├── db/
│   │   ├── database.py       # PostgreSQL connection & engine
│   │   └── models.py         # SQLAlchemy DB schemas
│   ├── schemas/
│   │   └── llm_outputs.py    # Pydantic models for structured AI output
│   └── worker/
│       └── celery_app.py     # Celery worker and Redis config
├── .env                      # Environment variables
├── docker-compose.yml        # Docker configuration for Postgres & Redis
├── requirements.txt          # Python dependencies
└── README.md
```

## ⚙️ Local Setup & Installation

**1. Clone the repository**
```bash
git clone https://github.com/yourusername/autonomous-code-reviewer.git
cd autonomous-code-reviewer
```

**2. Set up environment variables**
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=gsk_your_api_key_here
DATABASE_URL=postgresql+psycopg2://admin:password@localhost:5433/codereview_db
REDIS_URL=redis://localhost:6379/0
```

**3. Start Infrastructure (Redis & PostgreSQL)**
```bash
docker-compose up -d
```

**4. Install Dependencies**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**5. Start the Services**
You will need two terminals running simultaneously:

*Terminal 1 (FastAPI Server):*
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8001 --reload
```

*Terminal 2 (Celery Worker):*
```bash
celery -A src.worker.celery_app worker --loglevel=info
```

## 🔌 API Usage

Access the Swagger UI at `http://localhost:8001/docs` to interact with the endpoints.

**1. Submit Code for Review**
* `POST /api/v1/reviews`
* Instantly returns a `task_id` while Celery processes the code in the background.

**2. Check Status & Get Results**
* `GET /api/v1/reviews/{task_id}`
* Poll this endpoint to check if the status is `PENDING` or `SUCCESS`. Upon success, it returns the generated session ID linked to the AI's structured feedback in the database.

## 🔮 Future Work & Optimizations

As the system scales, the following architectural improvements are planned:

* **Database TTL (Time-To-Live):** Implement a scheduled Celery Beat task to prune records older than 7 days, preventing database bloat from iterative testing.
* **Smart Diffing:** Instead of passing entire files to the LLM on subsequent runs, pass only the git `diff`. This will drastically reduce token consumption for repetitive developer edits.
* **Semantic Hashing:** Enhance the `input_hash` mechanism to ignore whitespace or comment changes, returning cached results and bypassing the LLM entirely if the core logic hasn't changed.
* **Rate Limiting:** Implement IP-based limits on the FastAPI endpoint to prevent LLM API exhaustion.