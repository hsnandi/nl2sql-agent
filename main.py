# from fastapi import FastAPI
# from pydantic import BaseModel
# from typing import Any
# from sqlalchemy import create_engine, text, Column, Integer, String
# from sqlalchemy.orm import declarative_base, sessionmaker
# import re

# from typing_extensions import TypedDict, Literal
# from langgraph.graph import StateGraph, START, END
# from google import genai

# # -----------------------------
# # STEP 1: DB Setup
# # -----------------------------
# engine = create_engine("sqlite:///people.db")
# Base = declarative_base()
# SessionLocal = sessionmaker(bind=engine)

# class Person(Base):
#     __tablename__ = "people"
#     id = Column(Integer, primary_key=True)
#     name = Column(String)
#     age = Column(Integer)
#     city = Column(String)

# Base.metadata.create_all(engine)

# # -----------------------------
# # STEP 2: Gemini API Setup
# # -----------------------------
# API_KEY = "AIzaSyC8wWf4_0g1FND6qziTm-53VbaXQz4sA-g"
# client = genai.Client(api_key=API_KEY)

# # -----------------------------
# # STEP 3: Define LangGraph State & Nodes
# # -----------------------------
# class SQLState(TypedDict):
#     english_query: str
#     sql_query: str
#     result: Any

# def llm_node(state: SQLState) -> SQLState:
#     prompt = f"""
# You are an expert SQL generator.
# Convert the following natural language request into a VALID SQLite SQL query.

# Rules:
# - Use only the 'people' table.
# - Columns: id (int), name (string), age (int), city (string)
# - Output ONLY the SQL command. No explanation, no markdown.

# User request:
# "{state['english_query']}"
# """
#     response = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=prompt
#     )
#     sql_command = response.text.strip()
#     sql_command = re.sub(r"```.*?```", "", sql_command, flags=re.DOTALL).strip()
#     state["sql_query"] = sql_command
#     return state

# def sql_exec_node(state: SQLState) -> SQLState:
#     sql_command = state.get("sql_query")
#     if not sql_command:
#         state["result"] = "No SQL generated."
#         return state

#     if "where name" in sql_command.lower() and not sql_command.lower().startswith("select"):
#         sql_command = re.sub(
#             r"WHERE\s+name\s*=\s*'([^']+)'",
#             r"WHERE LOWER(name) = LOWER('\1')",
#             sql_command,
#             flags=re.IGNORECASE
#         )

#     try:
#         with engine.connect() as connection:
#             result = connection.execute(text(sql_command))
#             if sql_command.lower().startswith("select"):
#                 rows = result.fetchall()
#                 state["result"] = [dict(row._mapping) for row in rows]
#             else:
#                 connection.commit()
#                 state["result"] = "SQL executed successfully (non-select)."
#     except Exception as e:
#         state["result"] = f"ERROR: {e}"

#     return state

# def should_execute_sql(state: SQLState) -> Literal["sql_exec_node", END]:
#     return "sql_exec_node"

# # -----------------------------
# # STEP 4: Build LangGraph
# # -----------------------------
# graph = StateGraph(SQLState)
# graph.add_node("llm_node", llm_node)
# graph.add_node("sql_exec_node", sql_exec_node)

# graph.add_edge(START, "llm_node")
# graph.add_conditional_edges("llm_node", should_execute_sql, ["sql_exec_node", END])
# graph.add_edge("sql_exec_node", END)

# app_graph = graph.compile()

# # -----------------------------
# # STEP 5: FastAPI app
# # -----------------------------
# app = FastAPI(title="NL2SQL Agent")

# class QueryRequest(BaseModel):
#     query: str

# @app.post("/query")
# def process_query(request: QueryRequest):
#     final_state = app_graph.invoke({"english_query": request.query})
#     return {"english_query": request.query, "sql_query": final_state.get("sql_query"), "result": final_state.get("result")}

from fastapi import FastAPI
from pydantic import BaseModel
from langgraph_nodes import app_graph
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NL2SQL Agent")

class QueryRequest(BaseModel):
    query: str

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:8080"] for stricter control
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.post("/query")
def process_query(request: QueryRequest):
    final_state = app_graph.invoke({"english_query": request.query})
    return {
        "english_query": request.query,
        "sql_query": final_state.get("sql_query"),
        "result": final_state.get("result")
    }
