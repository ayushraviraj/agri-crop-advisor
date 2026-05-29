import sys
from typing import Literal
from langgraph.graph import StateGraph, END
from backend.state import AgriState
from backend.agents import (
    weather_node, scout_node, planner_node, safety_verifer_node,
    execution_node, rollback_node
)
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path=".env")

def build_agri_graph():
    workflow = StateGraph(AgriState)
    checkpointer = MemorySaver()

    # Add Nodes (Including Weather)
    workflow.add_node("weather", weather_node)
    workflow.add_node("scout", scout_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("safety", safety_verifer_node)
    workflow.add_node("executor", execution_node)
    workflow.add_node("rollback", rollback_node)

    # Set Entry Point to Weather
    workflow.set_entry_point("weather")

    # Define Transitions
    workflow.add_edge("weather", "scout")
    workflow.add_edge("scout", "planner")

    def route_after_planner(state: AgriState) -> Literal["safety", "END"]:
        if state.get("treatment_required") and state.get("inventory_reserved"):
            return "safety"
        elif state.get("treatment_required") and not state.get("inventory_reserved"):
             return "END"
        else:
            return "END"

    workflow.add_conditional_edges("planner", route_after_planner, {"safety": "safety", "END": END})

    def route_after_safety(state: AgriState) -> Literal["executor", "rollback"]:
        if state.get("safe_to_proceed"):
            return "executor"
        else:
            return "rollback"

    workflow.add_conditional_edges("safety", route_after_safety)
    
    workflow.add_edge("rollback", END)
    
    def route_after_execution(state: AgriState) -> Literal["END", "rollback"]:
        if state.get("phase") == "completed":
            return "END"
        else:
            return "rollback"

    workflow.add_conditional_edges("executor", route_after_execution, {"END": END, "rollback": "rollback"})

    # Interrupt before execution to get human approval
    return workflow.compile(checkpointer=checkpointer, interrupt_before=["executor"])

if __name__ == "__main__":
    app = build_agri_graph()

    if len(sys.argv) > 1:
        query = sys.argv[1].lower()
    else:
        query = "no input"

    image_path = None
    if len(sys.argv) > 2 and sys.argv[2] != "":
        image_path = sys.argv[2]

    # Initialize State (Removed manual health_score logic, let the agent do it!)
    initial_state = {
        "field_id": "User-Field",
        "crop_type": "Unknown",
        "city": "Kanpur", # Added default city for the weather agent
        "health_score": 1.0, # Default, scout will override
        "anomalies": [],
        "treatment_required": False,
        "treatment_type": None,
        "agent_id": "AI-System",
        "phase": "scouting",
        "inventory_reserved": False,
        "hardware_ready": False,
        "safe_to_proceed": False,
        "user_approval": None,
        "rollback_reason": None,
        "logs": [f"User Input: {query}"],
        "image_path": image_path
    }

    output_logs = []
    output_logs.append("--- RUNNING AGENTS ---")

    config = {"configurable": {"thread_id": "1"}}

    for event in app.stream(initial_state, config):
        for name, data in event.items():
            output_logs.append(f"\n[Node: {name}]")

            if name == "__interrupt__":
                output_logs.append("  Interrupt triggered. Waiting for approval.")
                continue

            for log in data.get("logs", []):
                output_logs.append(f"  {log}")

    # Human-in-the-loop interrupt handling
    curr_state = app.get_state(config)
    if curr_state.next:
        output_logs.append("\n--- HUMAN INTERRUPT ---")
        output_logs.append("Planner proposes treatment. Safety verified. Proceed? (Type 'yes' or 'no')")

        # Hardcoded 'yes' for testing, but simulates human input
        user_input = "yes" 
        
        if user_input.lower() == "yes":
            output_logs.append("User approved. Resuming execution...")

            for event in app.stream(None, config):
                for name, data in event.items():
                    output_logs.append(f"\n[Node: {name}]")
                    if name == "__interrupt__":
                        continue
                    for log in data.get("logs", []):
                        output_logs.append(f"  {log}")
        else:
            output_logs.append("User denied. Rolling back...")
            app.update_state(config, {"rollback_reason": "User denied approval"})

    print("\n".join(output_logs))