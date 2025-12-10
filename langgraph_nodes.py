import re
from typing import Any
from typing_extensions import TypedDict, Literal
from sqlalchemy import text
from langgraph.graph import StateGraph, START, END
from google import genai
from config import API_KEY
from db import engine

# -----------------------------
# STEP 2: Gemini API Setup
# -----------------------------
client = genai.Client(api_key=API_KEY)

# -----------------------------
# STEP 3: Define LangGraph State & Nodes
# -----------------------------
class SQLState(TypedDict):
    english_query: str
    sql_query: str
    result: Any

def llm_node(state: SQLState) -> SQLState:
    prompt = f"""
You are an expert SQL generator for a single table called 'people'.
Table schema:
- id (int, primary key)
- name (string)
- age (int)
- city (string)

Instructions:
1. Convert the user's natural language request into a valid SQL command.
2. Only use the 'people' table.
3. Always include a WHERE clause for UPDATE/DELETE.
4. Output ONLY the SQL command, no explanations or markdown.
5. If the user's request is ambiguous or the record doesn't exist, generate SQL that selects zero rows (e.g., WHERE 1=0).

User request: "{state['english_query']}"
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    sql_command = response.text.strip()
    sql_command = re.sub(r"```.*?```", "", sql_command, flags=re.DOTALL).strip()
    state["sql_query"] = sql_command
    return state

def sql_exec_node(state: SQLState) -> SQLState:
    sql_command = state.get("sql_query")
    
    if not sql_command:
        state["result"] = "No SQL generated. Please enter a valid query."
        return state

    # -----------------------------
    # Basic SQL safety check
    # -----------------------------
    allowed_keywords = ["select", "insert", "update", "delete"]
    if not any(sql_command.lower().startswith(k) for k in allowed_keywords):
        state["result"] = "Unsupported operation. Only SELECT, INSERT, UPDATE, DELETE are allowed."
        return state

    if "people" not in sql_command.lower():
        state["result"] = "Invalid table. Only 'people' table can be modified."
        return state

    # -----------------------------
    # Case-insensitive name handling
    # -----------------------------
    if "where name" in sql_command.lower() and not sql_command.lower().startswith("select"):
        sql_command = re.sub(
            r"WHERE\s+name\s*=\s*'([^']+)'",
            r"WHERE LOWER(name) = LOWER('\1')",
            sql_command,
            flags=re.IGNORECASE
        )

    try:
        with engine.connect() as connection:
            # -----------------------------
            # Pre-check for UPDATE/DELETE
            # -----------------------------
            if sql_command.lower().startswith(("update", "delete")):
                # Extract the WHERE clause (simplified)
                where_match = re.search(r"where\s+(.*)", sql_command, re.IGNORECASE)
                if where_match:
                    condition = where_match.group(1)
                    check_query = f"SELECT * FROM people WHERE {condition}"
                    existing = connection.execute(text(check_query)).fetchall()
                    if not existing:
                        state["result"] = f"No matching records found for condition: {condition}"
                        return state
                else:
                    state["result"] = "UPDATE/DELETE query must have a WHERE clause to target records."
                    return state

            # -----------------------------
            # Execute SQL
            # -----------------------------
            result = connection.execute(text(sql_command))
            if sql_command.lower().startswith("select"):
                rows = result.fetchall()
                state["result"] = [dict(row._mapping) for row in rows]
            else:
                connection.commit()
                state["result"] = f"SQL executed successfully: {sql_command.split()[0].upper()} operation done."

    except Exception as e:
        state["result"] = f"Error executing SQL: {str(e)}"

    return state


def should_execute_sql(state: SQLState) -> Literal["sql_exec_node", END]:
    return "sql_exec_node"

# -----------------------------
# STEP 4: Build LangGraph
# -----------------------------
graph = StateGraph(SQLState)
graph.add_node("llm_node", llm_node)
graph.add_node("sql_exec_node", sql_exec_node)

graph.add_edge(START, "llm_node")
graph.add_conditional_edges("llm_node", should_execute_sql, ["sql_exec_node", END])
graph.add_edge("sql_exec_node", END)

app_graph = graph.compile()
