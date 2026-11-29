import os
import json
import logging
from typing import Type, TypeVar
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from schemas import (
    StartupState,
    IdeaValidationOutput,
    MarketResearchOutput,
    CompetitorAnalysisOutput,
    BusinessModelOutput,
    FinancialPlanningOutput,
    InvestorPitchOutput,
)

load_dotenv()

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("StartupStrategyAgents")

T = TypeVar("T", bound=BaseModel)


def get_llm() -> ChatGroq:
    """Initialize Groq LLM using openai/gpt-oss-120b."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            pass
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from environment variables or Streamlit secrets.")
    return ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=api_key,
        temperature=0.25,
        max_retries=2,
    )


def run_structured_agent(
    agent_name: str,
    system_prompt: str,
    user_prompt: str,
    output_schema: Type[T],
) -> dict:
    """Reusable wrapper for structured output, logging, and error handling."""
    logger.info(f"[{agent_name}] Starting execution...")
    llm = get_llm()
    structured_llm = llm.with_structured_output(output_schema, method="json_schema")

    response: BaseModel = structured_llm.invoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
    )
    logger.info(f"[{agent_name}] Completed successfully.")
    return response.model_dump()


# ==============================================================================
# 1. STARTUP IDEA VALIDATION AGENT
# ==============================================================================
def idea_validation_node(state: StartupState) -> dict:
    system_prompt = (
        "You are an expert Y Combinator Startup Partner and Product Strategist. "
        "Critically evaluate the founder's startup idea, sharpen the problem statement, "
        "identify exact target audiences, suggest high-leverage improvements, and provide "
        "an objective feasibility score (1-10) with candid reasoning."
    )
    user_prompt = f"Startup Idea:\n{state['startup_idea']}"

    try:
        result = run_structured_agent(
            "IdeaValidationAgent", system_prompt, user_prompt, IdeaValidationOutput
        )
        return {"validation": result}
    except Exception as e:
        logger.error(f"[IdeaValidationAgent] Failed: {e}")
        return {"errors": state.get("errors", []) + [f"Idea Validation failed: {str(e)}"]}


# ==============================================================================
# 2. MARKET RESEARCH AGENT
# ==============================================================================
def market_research_node(state: StartupState) -> dict:
    system_prompt = (
        "You are a Senior Market Research Analyst at a top Venture Capital firm. "
        "Analyze current market trends, estimate realistic TAM, SAM, and SOM figures "
        "with clear bottom-up/top-down assumptions, identify core customer needs, and "
        "highlight high-growth market opportunities."
    )
    user_prompt = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Validated Idea Context:\n{json.dumps(state.get('validation', {}), indent=2)}"
    )

    try:
        result = run_structured_agent(
            "MarketResearchAgent", system_prompt, user_prompt, MarketResearchOutput
        )
        return {"market_research": result}
    except Exception as e:
        logger.error(f"[MarketResearchAgent] Failed: {e}")
        return {"errors": state.get("errors", []) + [f"Market Research failed: {str(e)}"]}


# ==============================================================================
# 3. COMPETITOR ANALYSIS AGENT
# ==============================================================================
def competitor_analysis_node(state: StartupState) -> dict:
    system_prompt = (
        "You are a Competitive Intelligence Strategist. Identify real-world direct and "
        "indirect competitors for this startup, compare their key features, analyze their "
        "strengths and weaknesses, and recommend concrete differentiation strategies."
    )
    user_prompt = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Validation:\n{json.dumps(state.get('validation', {}), indent=2)}\n\n"
        f"Market Research:\n{json.dumps(state.get('market_research', {}), indent=2)}"
    )

    try:
        result = run_structured_agent(
            "CompetitorAnalysisAgent", system_prompt, user_prompt, CompetitorAnalysisOutput
        )
        return {"competitor_analysis": result}
    except Exception as e:
        logger.error(f"[CompetitorAnalysisAgent] Failed: {e}")
        return {"errors": state.get("errors", []) + [f"Competitor Analysis failed: {str(e)}"]}


# ==============================================================================
# 4. BUSINESS MODEL AGENT
# ==============================================================================
def business_model_node(state: StartupState) -> dict:
    system_prompt = (
        "You are a SaaS and Startup Monetization Architect. Design a scalable business "
        "model, define primary and secondary revenue streams, recommend a data-backed "
        "pricing strategy, and outline the highest-ROI customer acquisition channels."
    )
    user_prompt = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Validation:\n{json.dumps(state.get('validation', {}), indent=2)}\n\n"
        f"Market & Competitors:\n{json.dumps(state.get('competitor_analysis', {}), indent=2)}"
    )

    try:
        result = run_structured_agent(
            "BusinessModelAgent", system_prompt, user_prompt, BusinessModelOutput
        )
        return {"business_model": result}
    except Exception as e:
        logger.error(f"[BusinessModelAgent] Failed: {e}")
        return {"errors": state.get("errors", []) + [f"Business Model failed: {str(e)}"]}


# ==============================================================================
# 5. FINANCIAL PLANNING AGENT
# ==============================================================================
def financial_planning_node(state: StartupState) -> dict:
    system_prompt = (
        "You are a Startup CFO and Financial Modeler. Estimate initial MVP startup costs, "
        "predict monthly operating expenses (burn rate), build a realistic 3-year revenue "
        "forecast aligned with the pricing strategy, and calculate the break-even point."
    )
    user_prompt = (
        f"Startup Idea:\n{state['startup_idea']}\n\n"
        f"Market Sizing:\n{json.dumps(state.get('market_research', {}), indent=2)}\n\n"
        f"Business Model:\n{json.dumps(state.get('business_model', {}), indent=2)}"
    )

    try:
        result = run_structured_agent(
            "FinancialPlanningAgent", system_prompt, user_prompt, FinancialPlanningOutput
        )
        return {"financial_plan": result}
    except Exception as e:
        logger.error(f"[FinancialPlanningAgent] Failed: {e}")
        return {"errors": state.get("errors", []) + [f"Financial Planning failed: {str(e)}"]}


# ==============================================================================
# 6. INVESTOR PITCH AGENT
# ==============================================================================
def investor_pitch_node(state: StartupState) -> dict:
    system_prompt = (
        "You are an Institutional Venture Capital Pitch Coach. Synthesize all prior "
        "research, competitive positioning, business model, and financial projections "
        "into an investor-ready strategy report and a crisp 8-to-10 slide pitch deck."
    )
    full_context = {
        "startup_idea": state["startup_idea"],
        "validation": state.get("validation"),
        "market_research": state.get("market_research"),
        "competitor_analysis": state.get("competitor_analysis"),
        "business_model": state.get("business_model"),
        "financial_plan": state.get("financial_plan"),
    }
    user_prompt = f"Complete Startup Strategy Dossier:\n{json.dumps(full_context, indent=2)}"

    try:
        result = run_structured_agent(
            "InvestorPitchAgent", system_prompt, user_prompt, InvestorPitchOutput
        )
        return {"investor_pitch": result}
    except Exception as e:
        logger.error(f"[InvestorPitchAgent] Failed: {e}")
        return {"errors": state.get("errors", []) + [f"Investor Pitch failed: {str(e)}"]}