# xAI Wellness App

A FastAPI application that generates personalized fitness and wellness plans using xAI's Grok API.

## Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your xAI API key
```

## Running

```bash
# Development (with auto-reload)
uvicorn main:app --reload

# Production
uvicorn main:app --host 0.0.0.0 --port 8000
```

API documentation available at http://localhost:8000/docs

## API Endpoints

### POST /register
Register a new user and generate initial wellness plan.

```json
{
  "name": "John Doe",
  "age": 35,
  "fitness_level": "intermediate"
}
```

### POST /plan
Get current plan or update based on progress.

```json
{
  "user_id": 1,
  "progress_data": "Lost 5 lbs, completed 3 workouts"
}
```

### POST /info
Query wellness information.

```json
{
  "query": "nutrition tips for beginners"
}
```

### POST /purchase
Simulate a retail purchase.

```json
{
  "user_id": 1,
  "item": "protein supplement"
}
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `XAI_API_KEY` | Your xAI Grok API key |
