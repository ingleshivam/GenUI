import json
import uuid
from langchain_core.messages import AIMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph.ui import push_ui_message

from src.state import AgentState
from src.student_data import INTENT_DATA_MAP

def get_llm():
    return ChatGroq(model="openai/gpt-oss-120b", temperature=0.1)


INTENT_SYSTEM = """You are an intent classifier for a student analytics dashboard.
Classify the user query into exactly one of these intents:
- pie_chart      → pass/fail distribution, result breakdown
- bar_chart      → subject marks, scores, subject averages
- attendance     → attendance distribution, attendance ranges
- leaderboard    → top students, rankings, best performers
- stat_cards     → overview, summary, total counts, general stats
- unclear        → anything that doesn't fit the above

Respond with ONLY the intent label, nothing else. Example: pie_chart"""


async def intent_node(state: AgentState) -> dict:
    llm = get_llm()
    last_message = state["messages"][-1]
    query = last_message.content if hasattr(last_message, "content") else str(last_message)

    response = await llm.ainvoke([
        {"role": "system", "content": INTENT_SYSTEM},
        {"role": "user",   "content": query},
    ])

    intent = response.content.strip().lower()
    valid_intents = {"pie_chart", "bar_chart", "attendance", "leaderboard", "stat_cards", "unclear"}
    if intent not in valid_intents:
        intent = "unclear"

    return {"intent": intent}


async def data_node(state: AgentState) -> dict:
    intent = state.get("intent", "stat_cards")
    fetcher = INTENT_DATA_MAP.get(intent, INTENT_DATA_MAP["stat_cards"])
    filtered_data = fetcher()
    return {"filtered_data": filtered_data}


UI_GENERATOR_SYSTEM = """You are a UI schema generator for a student analytics dashboard.
Given the intent and data, return a JSON object for rendering a UI component.

Schemas by intent:
- pie_chart:   {"component":"pie_chart","title":"...","data":[{"name":"...","value":N}]}
- bar_chart:   {"component":"bar_chart","title":"...","data":[{"subject":"...","average":N}]}
- attendance:  {"component":"bar_chart","title":"...","data":[{"range":"...","count":N}]}
- leaderboard: {"component":"leaderboard","title":"...","columns":["Name","Average","Status"],"rows":[{"name":"...","average":N,"status":"..."}]}
- stat_cards:  {"component":"stat_cards","title":"...","stats":[{"label":"...","value":"...","color":"green|red|blue|yellow"}]}

Return ONLY valid JSON. No markdown, no explanation."""


async def ui_generator_node(state: AgentState) -> dict:
    llm = get_llm()
    intent = state.get("intent", "stat_cards")
    filtered_data = state.get("filtered_data", {})
    retry_count = state.get("retry_count", 0)
    validation_error = state.get("validation_error", "")

    user_content = f"Intent: {intent}\nData: {json.dumps(filtered_data)}"
    if validation_error and retry_count > 0:
        user_content += f"\n\nPrevious attempt failed validation: {validation_error}\nPlease fix and return valid JSON."

    response = await llm.ainvoke([
        {"role": "system", "content": UI_GENERATOR_SYSTEM},
        {"role": "user",   "content": user_content},
    ])

    raw = response.content.strip().replace("```json", "").replace("```", "").strip()

    try:
        ui_schema = json.loads(raw)
    except json.JSONDecodeError as e:
        return {
            "validation_error": f"JSON parse error: {str(e)}",
            "retry_count": retry_count + 1,
        }

    message_id = str(uuid.uuid4())
    ai_message = AIMessage(id=message_id, content=f"Here's your {intent.replace('_', ' ')} visualization.")
    push_ui_message(intent, ui_schema, message=ai_message)

    return {
        "messages": [ai_message],
        "validation_error": "",
        "retry_count": 0,
    }


REQUIRED_KEYS = {
    "pie_chart":   {"component", "title", "data"},
    "bar_chart":   {"component", "title", "data"},
    "leaderboard": {"component", "title", "columns", "rows"},
    "stat_cards":  {"component", "title", "stats"},
}


async def validator_node(state: AgentState) -> dict:
    if state.get("validation_error"):
        return {}

    messages = state.get("messages", [])
    ui_messages = state.get("ui", [])
    if not ui_messages:
        return {"validation_error": "No UI message was generated"}

    latest_ui = ui_messages[-1]
    props = latest_ui.get("props", {})
    component = props.get("component", "")
    required = REQUIRED_KEYS.get(component, set())
    missing = required - set(props.keys())

    if missing:
        return {"validation_error": f"Missing required keys: {missing}"}

    if "data" in props and not props["data"]:
        return {"validation_error": "data array is empty"}
    if "rows" in props and not props["rows"]:
        return {"validation_error": "rows array is empty"}
    if "stats" in props and not props["stats"]:
        return {"validation_error": "stats array is empty"}

    return {"validation_error": ""}


async def reflection_node(state: AgentState) -> dict:
    """Just increments retry count — actual retry logic is in ui_generator_node."""
    retry_count = state.get("retry_count", 0)
    return {"retry_count": retry_count + 1}


async def clarify_node(state: AgentState) -> dict:
    message_id = str(uuid.uuid4())
    ai_message = AIMessage(
        id=message_id,
        content=(
            "I couldn't understand your request. Try asking something like:\n"
            "- 'Show pass/fail distribution as pie chart'\n"
            "- 'Average marks by subject'\n"
            "- 'Top 5 students leaderboard'\n"
            "- 'Show attendance distribution'\n"
            "- 'Give me an overview summary'"
        ),
    )
    return {"messages": [ai_message]}


async def response_node(state: AgentState) -> dict:
    """Final node — state is already updated, nothing more to do."""
    return {}
