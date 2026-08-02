# 🌱 GreenGuide AI

> **An AI-powered Multi-Agent Crop Disease Diagnosis and Advisory System built with LangGraph, FastAPI, and Streamlit.**

GreenGuide AI helps users identify crop diseases using crop images and symptoms. It uses a LangGraph-based multi-agent workflow along with real-time weather information to generate disease predictions, treatment recommendations, and preventive measures.

---

## ✨ Features

- 📸 Crop image and symptom-based disease analysis
- 🦠 AI-powered disease prediction with confidence score
- 💊 Treatment and prevention recommendations
- 🌦️ Real-time weather integration
- 🤖 Multi-agent workflow using LangGraph
- ⚡ FastAPI backend
- 🖥️ Streamlit frontend
- 💾 SQLite-based analysis history

---

## 📸 Screenshots

### 🏠 Home

![Home](screenshots/home.png)

### 🌿 Crop Analysis

![Crop Analysis](screenshots/img1.png)

### 🌦️ Disease & Weather Analysis

![Disease Analysis](screenshots/img2.png)

### 💊 Treatment & Prevention

![Treatment](screenshots/img3.png)

---

## 🤖 Multi-Agent Workflow

```text
User Input
    ↓
Scout Agent
    ↓
Planner Agent
    ↓
Safety Verifier
    ↓
Execution Agent
    ↓
Crop Recommendation
```

The system also includes a **Rollback Agent** for handling unsafe or failed execution and a **Weather Agent** for retrieving current environmental conditions.

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|------------|
| Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Multi-Agent | LangGraph |
| AI Framework | LangChain |
| Database | SQLite |
| Weather | Weather API |

---

## 📂 Project Structure

```text
GreenGuide-AI/
│
├── backend/
│   ├── agents.py
│   ├── main.py
│   ├── simulator.py
│   ├── state.py
│   └── weather_agent.py
│
├── database/
│   └── database.py
│
├── frontend/
│   └── ui.py
│
├── screenshots/
│   ├── home.png
│   ├── img1.png
│   ├── img2.png
│   └── img3.png
│
├── requirements.txt
└── README.md
```

---

## 🚀 Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/ayushraviraj/GreenGuide-AI.git
cd GreenGuide-AI
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Add Environment Variables

Create a `.env` file in the project root and add the required API keys.

> ⚠️ Never commit your `.env` file or API keys to GitHub.

### 4. Start FastAPI Backend

```bash
python -m uvicorn backend.main:app --reload
```

### 5. Start Streamlit Frontend

Open another terminal and run:

```bash
streamlit run frontend/ui.py
```

---

## 👨‍💻 Author

**Ayush Raviraj**

GitHub: https://github.com/ayushraviraj

---

## ⭐ Support

If you found **GreenGuide AI** useful, consider giving the repository a ⭐.
