# 🚀 AI Startup Strategy Advisor (Multi-Agent System)

An enterprise-grade, multi-agent AI system that transforms a raw startup concept into a validated business model, competitive analysis, 3-year financial projection, and investor-ready pitch deck. Built with **LangGraph**, **FastAPI**, **Groq (`openai/gpt-oss-120b`)**, **Pydantic**, and **Streamlit**.

---

## 📌 Overview & Business Problem

Early-stage founders often lack the time, budget, or domain expertise to conduct structured market research, competitor benchmarking, financial modeling, and investor pitch preparation simultaneously. 

**AI Startup Strategy Advisor** solves this by orchestrating **6 specialized AI agents** in a stateful LangGraph pipeline with **Pydantic structured outputs**, **session memory**, **Human-in-the-Loop (HITL) approval**, and **one-click PDF report generation**.

---

## 🧠 Multi-Agent Architecture

```text
[User Startup Idea]
        │
        ▼
┌───────────────────────────────────────┐
│  1. Startup Idea Validation Agent     │ ──► Problem statement, target audience, feasibility (1-10)
└───────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────┐
│  2. Market Research Agent             │ ──► Industry trends, TAM / SAM / SOM, customer needs
└───────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────┐
│  3. Competitor Analysis Agent         │ ──► Direct & indirect rivals, strengths/weaknesses, moat
└───────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────┐
│  4. Business Model Agent              │ ──► Monetization model, pricing tiers, acquisition channels
└───────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────┐
│  5. Financial Planning Agent          │ ──► MVP startup costs, burn rate, 3-yr revenue, break-even
└───────────────────────────────────────┘
        │
        ▼
⏸️  [Human-in-the-Loop Approval Gate]   ──► Founder reviews Agents 1–5 & adds optional notes
        │
        ▼
┌───────────────────────────────────────┐
│  6. Investor Pitch Agent              │ ──► Executive summary, GTM plan, funding ask, 8-10 slides
└───────────────────────────────────────┘
        │
        ▼
[Complete Startup Strategy & PDF Export]

✨ Key Features6-Agent Collaborative Pipeline (LangGraph): Sequential state propagation where downstream agents build upon validated upstream insights.Strict Structured Outputs (Pydantic + Groq): Every agent enforces typed JSON schemas (method="json_schema") powered by openai/gpt-oss-120b on Groq.Human-in-the-Loop (HITL) Checkpoint: Execution automatically pauses after Financial Planning (interrupt_before=["investor_pitcher"]), allowing founders to review findings and inject custom notes before generating the final pitch deck.Session Memory & History: Powered by LangGraph MemorySaver and thread_id tracking so users can revisit past strategy sessions.RESTful API with Swagger Docs: Clean FastAPI backend with interactive OpenAPI documentation at /docs.One-Click PDF Export: Generates a formatted, investor-ready PDF report (Startup_Strategy_Report.pdf) directly from the Streamlit dashboard.🛠️ Tech StackLayerTechnologyAgent OrchestrationLangGraph, LangChainLLM InferenceGroq API (openai/gpt-oss-120b)Data ValidationPydantic v2Backend APIFastAPI, UvicornFrontend UIStreamlitPDF GenerationFPDF2

📂 Project Structure

AI Startup Strategy Advisor/
├── agents.py             # All 6 specialized AI agents, Groq LLM wrapper & logging
├── app.py                # Streamlit UI, HITL approval interface, session history & PDF export
├── graph.py              # LangGraph StateGraph definition, edges & MemorySaver checkpointer
├── main.py               # FastAPI server exposing strategy start, approval & session endpoints
├── schemas.py            # Pydantic output models for all 6 agents & LangGraph StartupState
├── requirements.txt      # Project dependencies
├── .gitignore            # Git ignore rules
├── docs/                 # Architecture diagrams & presentation slides
└── sample_outputs/       # Example generated PDF strategy reports

⚙️ Local Setup & Installation
1. Clone the Repository
Bash
git clone [https://github.com/](https://github.com/)<your-username>/ai-startup-strategy-advisor.git
cd ai-startup-strategy-advisor

2. Create and Activate a Virtual Environment
Windows (PowerShell):

PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

macOS / Linux:

Bash
python3 -m venv venv
source venv/bin/activate
3. Install Dependencies
Bash
pip install -r requirements.txt
4. Configure Environment Variables
Create a .env file in the project root directory and add your Groq API key:

Code snippet
GROQ_API_KEY=gsk_your_groq_api_key_here
▶️ Running the Application
You will need two terminals running simultaneously:

Terminal 1 — Start the FastAPI Backend
Bash
uvicorn main:app --reload
Backend API runs at: http://127.0.0.1:8000

Interactive Swagger API Docs: http://127.0.0.1:8000/docs

Terminal 2 — Start the Streamlit Frontend
Bash
streamlit run app.py
Frontend UI opens at: http://localhost:8501

🔌 API Endpoints
Method	Endpoint	Description
GET	/health	Health check returning active server and LLM status
POST	/api/strategy/start	Runs Agents 1–5 and pauses at the Human Approval checkpoint
POST	/api/strategy/approve	Resumes the graph with optional founder notes to run Agent 6
GET	/api/strategy/session/{thread_id}	Retrieves saved LangGraph state for a given session ID
📄 Sample Output
An example full strategy report generated by the system is available in sample_outputs/Startup_Strategy_Report.pdf.