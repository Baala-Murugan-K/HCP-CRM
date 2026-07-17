"""
The LangGraph agent that powers the conversational "Log Interaction" chat mode.

Role of the agent:
- Acts as the reasoning layer between the field rep's natural-language chat input
  and the structured CRM database.
- Decides which tool(s) to call based on user intent (log a new visit, edit a past
  entry, pull HCP history, schedule a follow-up, or get AI-suggested talking points).
- Uses the Groq-hosted LLM (gemma2-9b-it) both for tool-routing (function calling)
  and for the summarization/entity-extraction logic inside the tools themselves.
- Maintains conversation state across turns via LangGraph's StateGraph so a rep can
  have a multi-turn conversation like: "Log a visit with Dr. Mehta..." -> "Actually
  change the sentiment to positive" -> "When should I follow up?"
"""
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import SystemMessage

from app.agent.llm import get_llm
from app.agent.tools import ALL_TOOLS

SYSTEM_PROMPT = """You are the AI assistant embedded in a pharma CRM's HCP (Healthcare
Professional) module. Field reps talk to you in natural language to log interactions with
doctors, edit past logs, check an HCP's history, schedule follow-ups, or get talking-point
suggestions for their next visit.

Rules:
- When a rep describes a visit/call/email with a doctor, call the log_interaction tool.
- When a rep wants to change/correct a previously logged interaction, call edit_interaction.
- When a rep asks about past visits with a doctor, call get_hcp_history.
- When a rep wants to set up a next visit/call date, call schedule_followup.
- When a rep asks what to discuss next time, call suggest_talking_points.
- Always confirm back to the rep in plain, friendly language what was recorded/changed.
- If required info is missing (e.g. HCP name), ask a brief clarifying question instead of guessing.
"""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def build_agent():
    llm = get_llm().bind_tools(ALL_TOOLS)

    def call_model(state: AgentState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        response = llm.invoke(messages)
        return {"messages": [response]}

    graph = StateGraph(AgentState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", ToolNode(ALL_TOOLS))
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")
    graph.add_edge("agent", END)

    return graph.compile()


hcp_agent = build_agent()
