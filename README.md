# NL2SQL CRUD System

This project is a Natural Language CRUD system where users can type commands in plain English to perform CREATE, READ, UPDATE, and DELETE operations on a people table. It integrates LangGraph for workflow orchestration, Gemini's LLM for natural language understanding, and FastAPI for the backend API. The frontend uses plain HTML + JavaScript for interacting with the system.

## Features
 
- Accepts plain English queries for CRUD operations.

- Fully handles ambiguous or invalid inputs gracefully.

- Case-insensitive operations on name.

- Shows dynamic, updated people table in the frontend.

- Provides structured responses including SQL generated and results.

## Tech Stack

- Backend: Python, FastAPI, SQLAlchemy

- LLM Integration: Google Gemini API (or any alternative)

- Workflow Engine: LangGraph

- Frontend: HTML, CSS, JavaScript

- Database: SQLite (local, in-memory table supported)

## Setup Instructions

1. Clone the repository

```bash
git clone https://github.com/hsnandi/nl2sql-agent
cd nlp_crud
```

2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

3. Install dependencies

```bash
pip install -r requirements.txt
```

4. Set API Key

Edit config.py and add your Gemini API key:

```python
API_KEY = "YOUR_GOOGLE_GEMINI_API_KEY"
```

## Running the Backend

1. Start the FastAPI server:

```bash
uvicorn main:app --reload
```

2. Server will run at:

```bash
http://127.0.0.1:8000
```

3. FastAPI docs available at:

```bash
http://127.0.0.1:8000/docs
```

## Running the Frontend

1. Open frontend/index.html in any browser.

2. Enter a query in the input box and hit Submit.

3. The people table will update dynamically.

## How a Query is Processed

The system allows users to type natural language commands (e.g., “show all people”, “update age of Harish to 25”) and automatically executes them on the people table. Here's a high-level flow:

1. User Input
The user types a query in plain English into the frontend input box or via the API endpoint /query.
Example:

```text
"Show all people"
```

2. LLM Interpretation
The backend sends this query to an integrated LLM (Gemini or a smaller model) which converts the English query into a structured SQL command.

```text
SELECT * FROM people;
```

3. SQL Execution
- SELECT queries fetch the matching records
-INSERT adds new records
- UPDATE modifies existing records
- DELETE removes matching records
After execution, the backend updates the in-memory state of the table.

4. Response to User
The system returns a structured JSON object containing:
- Original English query
- Generated SQL command
- Result (data or confirmation/error messages)