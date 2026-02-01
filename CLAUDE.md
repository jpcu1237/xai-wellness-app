# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

FastAPI wellness application that uses xAI's Grok API to generate personalized fitness and wellness plans. Implements control group assignment logic based on US Patent 7412511B2.

## Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run development server (with auto-reload)
uvicorn main:app --reload

# Run production server
uvicorn main:app --host 0.0.0.0 --port 8000

# Alternative: run directly
python main.py
```

API docs available at http://localhost:8000/docs when running.

## Architecture

Single-file application (`main.py`) with:

- **Framework**: FastAPI with Uvicorn ASGI server
- **Database**: SQLite (`wellness.db`) with direct SQL queries (no ORM)
- **LLM**: xAI Grok API (`grok-4-1-fast-reasoning` model)
- **Validation**: Pydantic models for request/response

### API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `POST /register` | Register user, assign control group, generate initial plan via Grok |
| `POST /plan` | Get current plan or update based on progress data |
| `POST /info` | Query wellness information from Grok |
| `POST /purchase` | Simulate retail purchase |

### Control Group Logic

Users assigned to groups based on age + fitness level:
- Age < 30: "Young {fitness_level}"
- Age 30-50: "Mid {fitness_level}"
- Age > 50: "Senior {fitness_level}"

### Database Schema

```sql
users (id, name, age, fitness_level, control_group, plan, progress_data)
```

## Dependencies

Python 3.12+ with packages: fastapi, uvicorn, pydantic, requests

Note: Many additional packages installed in venv (sqlalchemy, alembic, pandas, etc.) but not currently used in main.py.
