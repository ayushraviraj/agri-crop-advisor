from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
import shutil
import uuid
import os
import json

# Consolidated imports at the top (PEP 8 Standard)
from database.database import save_history, get_history, clear_history
from backend.agents import app as langgraph_app

app = FastAPI()

# Updated to match your project's folder structure
UPLOAD_DIR = os.path.join("temp", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

def cleanup_file(filepath: str):
    """Utility function to delete the image file after processing"""
    if filepath and os.path.exists(filepath):
        try:
            os.remove(filepath)
        except Exception as e:
            print(f"Error deleting temporary file: {e}")

@app.get("/")
def home():
    return {"message": "AI Crop Advisor Backend Running"}

@app.post("/analyze")
async def analyze_crop(
    background_tasks: BackgroundTasks, # Added background tasks for cleanup
    query: str = Form(...),
    city: str = Form(...),
    image: UploadFile = File(None)
):
    image_path = None

    # Save uploaded image
    if image:
        filename = f"{uuid.uuid4()}.jpg"
        image_path = os.path.join(UPLOAD_DIR, filename)

        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
            
        # Schedule the image to be deleted AFTER the response is sent to the frontend
        background_tasks.add_task(cleanup_file, image_path)

    # Initial LangGraph state
    initial_state = {
        "agent_id": "farmer_001",
        "field_id": "field_001",
        "phase": "scouting",
        "logs": [f"User Input: {query}"],
        "image_path": image_path,
        "weather_data": {},
        "city": city
    }

    try:
        # Run the Multi-Agent System
        result = langgraph_app.invoke(initial_state)
    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }
        
    analysis = result.get("analysis", {})

    # Save to SQLite Database
    try:
        save_history(
            query=query,
            city=city,
            disease=analysis.get("disease", "Unknown"),
            confidence=analysis.get("confidence", "N/A"),
            analysis=analysis
        )
    except Exception as e:
        print("History Save Error:", e)
        
    return {
        "result": result
    }

@app.get("/history")
def history():
    try:
        rows = get_history()
        history_data = []

        for row in rows:
            history_data.append({
                "id": row[0],
                "query": row[1],
                "city": row[2],
                "disease": row[3],
                "confidence": row[4],
                "analysis": json.loads(row[5]),
                "created_at": row[6]
            })

        return history_data

    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }

@app.delete("/history")
def delete_history():
    clear_history()
    return {
        "message": "History cleared"
    }