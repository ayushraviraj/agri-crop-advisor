# AI Crop Advisor

## Overview

AI Crop Advisor is a multi-agent crop advisory system that helps farmers identify crop diseases using text and image inputs. The system integrates weather information and provides treatment and prevention recommendations.

## Features

* Crop disease analysis
* Image-based diagnosis
* Weather-aware recommendations
* Multi-agent workflow using LangGraph
* FastAPI backend
* Streamlit frontend
* SQLite history tracking
* Previous analysis retrieval

## Tech Stack

* Python
* FastAPI
* Streamlit
* LangGraph
* SQLite
* OpenRouter API
* OpenWeather API

## Architecture

Frontend (Streamlit)
→ FastAPI Backend
→ LangGraph Multi-Agent System
→ Weather API + AI Model
→ SQLite Database

## Agents

* Weather Agent
* Scout Agent
* Planner Agent
* Safety Agent
* Executor Agent

## Setup

Install dependencies:

pip install -r requirements.txt

Run Backend:

uvicorn backend.main:app --reload

Run Frontend:

streamlit run frontend/ui.py
