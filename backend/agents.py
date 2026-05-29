from backend.simulator import AgriSimulator
from backend.state import AgriState
import uuid
import os
from dotenv import load_dotenv
load_dotenv()
from openai import OpenAI
import base64
import json
import time
from backend.weather_agent import get_weather
from langgraph.graph import StateGraph, END
from PIL import Image
import io

# Initialize OpenAI client (using OpenRouter)
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

sim = AgriSimulator()

def encode_image(image_path):
    # Use 'with' to ensure the file safely closes after reading
    with Image.open(image_path) as img:
        
        # FIX: If the image is a PNG with transparency (RGBA), convert it to standard RGB
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        # Reduce image size
        img.thumbnail((512, 512))

        buffer = io.BytesIO()

        img.save(
            buffer,
            format="JPEG",
            quality=40,
            optimize=True
        )

        return base64.b64encode(buffer.getvalue()).decode("utf-8")

def weather_node(state: AgriState):
    weather = get_weather(state["city"])
    logs = [
        f"Weather: Temp {weather['temperature']}°C, Humidity {weather['humidity']}%, Wind {weather['wind_speed']} m/s"
    ]
    return {
        "weather_data": weather,
        "logs": logs
    }

def scout_node(state: AgriState) -> dict:
    query = state["logs"][0].lower()
    has_image = bool(state.get("image_path"))

    # If the user uploads an image, we MUST trigger the AI planner to look at it.
    if "yellow" in query or "spots" in query or "disease" in query or has_image:
        health_score = 0.4
        anomalies = ["Anomaly detected from text input or image analysis required"]
    else:
        health_score = 0.9
        anomalies = []

    logs = [f"Scout: Found {len(anomalies)} anomalies. Health score: {health_score:.2f}"]

    return {
        "health_score": health_score,
        "anomalies": anomalies,
        "phase": "planning",
        "logs": logs
    }

def planner_node(state: AgriState) -> dict:
    query = state["logs"][0].replace("User Input: ", "")
    image_path = state.get("image_path")

    if state["health_score"] < 0.7:
        prompt = f"""
You are an expert agricultural AI. Analyze the specific crop issue based STRICTLY on the provided image and user query. Do NOT guess generic diseases.

User Query:
{query}

Current Weather Context:
Temperature: {state['weather_data']['temperature']}°C
Humidity: {state['weather_data']['humidity']}%
Wind Speed: {state['weather_data']['wind_speed']} m/s

IMPORTANT: Return ONLY valid JSON.

Format:
{{
    "disease": "Specific disease name based ONLY on visible symptoms",
    "confidence": "Estimated percentage (e.g., '85%', '92%')",
    "symptoms": [
        "Specific visible symptom 1",
        "Specific visible symptom 2"
    ],
    "treatment": [
        "Actionable treatment 1",
        "Actionable treatment 2"
    ],
    "prevention": [
        "Prevention method 1",
        "Prevention method 2"
    ]
}}

Rules:
- Base your diagnosis STRICTLY on the visual evidence in the image and the text in the User Query.
- Keep response SHORT.
- Max 2 symptoms, 2 treatments, 2 prevention points.
- No explanation or extra text.
- Estimate "confidence" realistically based on how clear the symptoms/image are.
"""

        content = [{"type": "text", "text": prompt}]
        
        if image_path:
            base64_image = encode_image(image_path)

            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}"
                }
            })

        start = time.time()

        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            temperature=0.2,
            max_tokens=250,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": content
                }
            ]
        )

        print("LLM TIME:", time.time() - start)

        result_text = response.choices[0].message.content.strip()

        try:
            ai_result = json.loads(result_text)
        except json.JSONDecodeError as e:
            ai_result = {
                "error": "Failed to parse AI response into JSON",
                "raw_response": result_text,
                "exception_details": str(e)
            }

        logs = [f"AI Recommendation:\n{json.dumps(ai_result, indent=2)}"]

        return {
            "treatment_required": True,
            "treatment_type": "AI Generated",
            "inventory_reserved": True,
            "phase": "verifying",
            "logs": logs,
            "analysis": ai_result
        }

    return {
        "treatment_required": False,
        "phase": "completed",
        "logs": ["Planner: No treatment required. Field is healthy."]
    }

def safety_verifer_node(state: AgriState) -> dict:
    safety_data = sim.check_safety_conditions()
    logs = [f"Safety: Wind speed {safety_data['wind_speed']} km/h. Safe to proceed: {safety_data['is_safe']}"]
    return {
        "safe_to_proceed": safety_data["is_safe"],
        "phase": "approving",
        "logs": logs
    }

def execution_node(state: AgriState) -> dict:
    success = sim.execute_spraying(state["agent_id"], state["field_id"])
    if success:
        return {
            "phase": "completed",
            "logs": ["Executor: Treatment successfully applied to field."]
        }
    else:
        return {
            "phase": "failed",
            "rollback_reason": "Hardware failure during spraying",
            "logs": ["Executor: Hardware failure! Initiating rollback."]
        }

def rollback_node(state: AgriState) -> dict:
    sim.rollback(state["agent_id"])
    return {
        "phase": "failed",
        "inventory_reserved": False,
        "logs": [f"Rollback: All resources released. Reason: {state.get('rollback_reason', 'Unknown')}"]
    }

# --- Graph Setup ---
workflow = StateGraph(AgriState)

workflow.add_node("scout", scout_node)
workflow.add_node("planner", planner_node)
workflow.add_node("safety", safety_verifer_node)
workflow.add_node("executor", execution_node)
workflow.add_node("rollback", rollback_node)
workflow.add_node("weather", weather_node)

workflow.set_entry_point("weather")
workflow.add_edge("weather", "scout")
workflow.add_edge("scout", "planner")

def planner_router(state: AgriState):
    if not state.get("treatment_required"):
        return END
    return "safety"

def safety_router(state: AgriState):
    if state.get("safe_to_proceed"):
        return "executor"
    return "rollback"

workflow.add_conditional_edges("planner", planner_router)
workflow.add_conditional_edges("safety", safety_router)

workflow.add_edge("executor", END)
workflow.add_edge("rollback", END)

# Compile graph
app = workflow.compile()