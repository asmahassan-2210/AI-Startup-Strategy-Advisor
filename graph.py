from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from schemas import StartupState
from agents import (
    idea_validation_node,
    market_research_node,
    competitor_analysis_node,
    business_model_node,
    financial_planning_node,
    investor_pitch_node,
)


def build_startup_graph(enable_human_approval: bool = True):
    """Builds and compiles the 6-agent LangGraph workflow with session memory."""
    workflow = StateGraph(StartupState)

    # Register the 6 required agent nodes
    workflow.add_node("idea_validator", idea_validation_node)
    workflow.add_node("market_researcher", market_research_node)
    workflow.add_node("competitor_analyst", competitor_analysis_node)
    workflow.add_node("business_modeler", business_model_node)
    workflow.add_node("financial_planner", financial_planning_node)
    workflow.add_node("investor_pitcher", investor_pitch_node)

    # Sequential execution pipeline matching assignment workflow
    workflow.add_edge(START, "idea_validator")
    workflow.add_edge("idea_validator", "market_researcher")
    workflow.add_edge("market_researcher", "competitor_analyst")
    workflow.add_edge("competitor_analyst", "business_modeler")
    workflow.add_edge("business_modeler", "financial_planner")
    workflow.add_edge("financial_planner", "investor_pitcher")
    workflow.add_edge("investor_pitcher", END)

    # In-memory session persistence (tracks thread_id across requests)
    checkpointer = MemorySaver()

    # Bonus feature: Pause right before generating the final investor pitch
    interrupt_nodes = ["investor_pitcher"] if enable_human_approval else []

    return workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=interrupt_nodes,
    )


# Default compiled graph instance
startup_graph = build_startup_graph(enable_human_approval=True)