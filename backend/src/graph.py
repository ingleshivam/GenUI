from langgraph.graph import StateGraph, END

from src.nodes import clarify_node, data_node, intent_node, reflection_node, response_node, ui_generator_node, validator_node
from src.state import AgentState

MAX_RETRIES = 3


def route_after_intent(state: AgentState) -> str:
    """After intent classification, go to clarify if unclear else fetch data."""
    if state.get("intent") == "unclear":
        return "clarify_node"
    return "data_node"


def route_after_validation(state: AgentState) -> str:
    """After validation, reflect if invalid (up to MAX_RETRIES), else respond."""
    has_error = bool(state.get("validation_error"))
    retry_count = state.get("retry_count", 0)

    if has_error and retry_count < MAX_RETRIES:
        return "reflection_node"
    return "response_node"


def build_graph():
    builder = StateGraph(AgentState)

    builder.add_node("intent_node",       intent_node)
    builder.add_node("data_node",         data_node)
    builder.add_node("ui_generator_node", ui_generator_node)
    builder.add_node("validator_node",    validator_node)
    builder.add_node("reflection_node",   reflection_node)
    builder.add_node("clarify_node",      clarify_node)
    builder.add_node("response_node",     response_node)

    builder.set_entry_point("intent_node")

    builder.add_conditional_edges(
        "intent_node",
        route_after_intent,
        {
            "clarify_node": "clarify_node",
            "data_node":    "data_node",
        },
    )

    builder.add_edge("data_node",         "ui_generator_node")
    builder.add_edge("ui_generator_node", "validator_node")

    builder.add_conditional_edges(
        "validator_node",
        route_after_validation,
        {
            "reflection_node": "reflection_node",
            "response_node":   "response_node",
        },
    )

    builder.add_edge("reflection_node", "ui_generator_node")

    builder.add_edge("clarify_node",  END)
    builder.add_edge("response_node", END)

    return builder.compile()


graph = build_graph()
