import uuid
import logging
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from graph import startup_graph

logger = logging.getLogger("StartupStrategyAPI")

app = FastAPI(
    title="AI Startup Strategy Advisor API",
    description="Multi-Agent Startup Strategy & Investor Pitch System powered by LangGraph and Groq.",
    version="1.0.0",
)

# Enable CORS so Streamlit or Next.js frontends can communicate cleanly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Request / Response Models ---
class StrategyRequest(BaseModel):
    startup_idea: str = Field(..., min_length=10, description="Detailed description of the startup idea.")
    thread_id: Optional[str] = Field(default=None, description="Optional session ID to continue an existing thread.")


class ApprovalRequest(BaseModel):
    thread_id: str = Field(..., description="Session thread ID awaiting human approval.")
    approved: bool = Field(default=True, description="Whether the founder approves generating the final pitch.")
    updated_notes: Optional[str] = Field(default=None, description="Optional founder edits/notes before final pitch.")


# --- Endpoints ---
@app.get("/health")
def health_check():
    return {"status": "healthy", "model": "openai/gpt-oss-120b"}


@app.post("/api/strategy/start")
def start_strategy_pipeline(request: StrategyRequest):
    """
    Runs Agents 1 through 5 (Validation -> Market -> Competitor -> Business Model -> Financial Plan)
    and pauses before Agent 6 (Investor Pitch) for Human-in-the-Loop approval.
    """
    thread_id = request.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "startup_idea": request.startup_idea,
        "validation": None,
        "market_research": None,
        "competitor_analysis": None,
        "business_model": None,
        "financial_plan": None,
        "investor_pitch": None,
        "human_approved": False,
        "errors": [],
    }

    try:
        logger.info(f"Starting strategy pipeline for thread_id={thread_id}")
        result = startup_graph.invoke(initial_state, config=config)
        snapshot = startup_graph.get_state(config)

        return {
            "thread_id": thread_id,
            "status": "awaiting_approval" if snapshot.next else "completed",
            "next_step": list(snapshot.next),
            "data": result,
        }
    except Exception as e:
        logger.error(f"Pipeline execution error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/strategy/approve")
def approve_and_generate_pitch(request: ApprovalRequest):
    """
    Resumes the LangGraph workflow after human approval to execute Agent 6 (Investor Pitch Agent).
    """
    config = {"configurable": {"thread_id": request.thread_id}}
    snapshot = startup_graph.get_state(config)

    if not snapshot.values:
        raise HTTPException(status_code=404, detail="Session thread_id not found.")

    if not request.approved:
        return {
            "thread_id": request.thread_id,
            "status": "rejected_by_user",
            "data": snapshot.values,
        }

    try:
        # Update state with human approval (and optional founder notes)
        state_updates = {"human_approved": True}
        if request.updated_notes:
            current_idea = snapshot.values.get("startup_idea", "")
            state_updates["startup_idea"] = f"{current_idea}\n\nFounder Additional Notes: {request.updated_notes}"

        startup_graph.update_state(config, state_updates)

        # Resume graph execution from the interrupt point (investor_pitcher)
        logger.info(f"Resuming pipeline for thread_id={request.thread_id}")
        final_result = startup_graph.invoke(None, config=config)

        return {
            "thread_id": request.thread_id,
            "status": "completed",
            "data": final_result,
        }
    except Exception as e:
        logger.error(f"Approval resumption error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/strategy/session/{thread_id}")
def get_session_state(thread_id: str):
    """Retrieve saved session memory for a given thread_id."""
    config = {"configurable": {"thread_id": thread_id}}
    snapshot = startup_graph.get_state(config)

    if not snapshot.values:
        raise HTTPException(status_code=404, detail="Session not found.")

    return {
        "thread_id": thread_id,
        "status": "awaiting_approval" if snapshot.next else "completed",
        "data": snapshot.values,
    }