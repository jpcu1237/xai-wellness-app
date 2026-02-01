import sqlite3
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import json
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="xAI Wellness API App", description="Based on Patent US7412511B2")

# xAI Grok API Configuration
XAI_API_URL = "https://api.x.ai/v1/chat/completions"
XAI_API_KEY = os.getenv("XAI_API_KEY")
MODEL = "grok-4-1-fast-reasoning"  # Use latest Grok model

# In-memory SQLite DB setup
conn = sqlite3.connect('wellness.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age INTEGER,
        fitness_level TEXT,  -- e.g., beginner, intermediate, advanced
        control_group TEXT,
        plan TEXT,
        progress_data TEXT
    )
''')
conn.commit()

# Models
class UserRegistration(BaseModel):
    name: str
    age: int
    fitness_level: str  # beginner, intermediate, advanced

class PlanRequest(BaseModel):
    user_id: int
    progress_data: Optional[str] = None  # e.g., "Lost 5 lbs, completed 3 workouts"

class InfoQuery(BaseModel):
    query: str  # e.g., "nutrition tips for beginners"

class PurchaseRequest(BaseModel):
    user_id: int
    item: str  # e.g., "protein supplement"

# Helper: Assign control group based on patent logic (demographics)
def assign_control_group(age: int, fitness_level: str) -> str:
    if age < 30:
        return f"Young {fitness_level.capitalize()}"
    elif 30 <= age <= 50:
        return f"Mid {fitness_level.capitalize()}"
    else:
        return f"Senior {fitness_level.capitalize()}"

# Helper: Call Grok API for generation
def call_grok(prompt: str) -> str:
    headers = {
        "Authorization": f"Bearer {XAI_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 500
    }
    response = requests.post(XAI_API_URL, headers=headers, json=data)
    
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    
    else:
        error_detail = f"Grok API failed: {response.status_code} - {response.text}"
        print(error_detail)  # also logs to terminal
        raise HTTPException(status_code=500, detail=error_detail)

# Endpoint: Register user and assign group/plan
@app.post("/register")
def register_user(user: UserRegistration):
    group = assign_control_group(user.age, user.fitness_level)
    
    # Generate initial plan using Grok
    prompt = f"Create a personalized wellness improvement plan for a {user.age}-year-old {user.fitness_level} user in the '{group}' control group. Include fitness, nutrition, and goals based on practical guidelines."
    plan = call_grok(prompt)
    
    cursor.execute('''
        INSERT INTO users (name, age, fitness_level, control_group, plan)
        VALUES (?, ?, ?, ?, ?)
    ''', (user.name, user.age, user.fitness_level, group, plan))
    conn.commit()
    user_id = cursor.lastrowid
    return {"user_id": user_id, "control_group": group, "initial_plan": plan}

# Endpoint: Get/update plan
@app.post("/plan")
def get_or_update_plan(req: PlanRequest):
    cursor.execute("SELECT * FROM users WHERE id = ?", (req.user_id,))
    user = cursor.fetchone()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if req.progress_data:
        # Update plan based on progress (patent: adjust if inconsistent)
        prompt = f"User in '{user[4]}' group reported: '{req.progress_data}'. Update their wellness plan accordingly, reassign group if needed."
        new_plan = call_grok(prompt)
        
        # Simple reassign logic
        new_group = user[4]  # Default same group
        if "reassign" in new_plan.lower():  # Simulated check
            new_group = assign_control_group(user[2], user[3])  # Recompute
        
        cursor.execute("UPDATE users SET plan = ?, control_group = ?, progress_data = ? WHERE id = ?", 
                       (new_plan, new_group, req.progress_data, req.user_id))
        conn.commit()
        return {"updated_plan": new_plan, "control_group": new_group}
    
    return {"current_plan": user[5]}

# Endpoint: Query wellness info (patent: access info or chat)
@app.post("/info")
def get_info(query: InfoQuery):
    prompt = f"Provide wellness advice on '{query.query}' based on evidence-based guidelines."
    advice = call_grok(prompt)
    return {"advice": advice}

# Endpoint: Simulate purchase (patent: retail access)
@app.post("/purchase")
def purchase(req: PurchaseRequest):
    cursor.execute("SELECT * FROM users WHERE id = ?", (req.user_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="User not found")
    
    # Simulate order
    return {"order_id": "mock123", "item": req.item, "status": "Processed"}
