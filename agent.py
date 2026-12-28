from typing import TypedDict

import psycopg
import sqlglot
from langgraph.graph import StateGraph, START, END

from ask import generate_sql, run_sql

MAX_ATTEMPTS = 3

class State(TypedDict, total=False):
    question: str
    sql: str
    error: str | None
    attempts: int
    headers: list
    rows: list

def write_query(state: State):
    prompt = state["question"]
    if state.get("error"):
        prompt += (f"\n\nYour previous query:\n{state['sql']}\n"
                   f"failed with:\n{state['error']}\nFix it.")
    return {"sql": generate_sql(prompt),
            "attempts": state.get("attempts", 0) + 1}

def execute_query(state: State):
    try:
        headers, rows = run_sql(state["sql"])
        return {"headers": headers, "rows": rows, "error": None}
    except (ValueError, psycopg.Error, sqlglot.errors.SqlglotError) as e:
        print(f"Attempt {state['attempts']} failed: {e}")
        return {"error": str(e)}

def next_step(state: State):
    if state["error"] and state["attempts"] < MAX_ATTEMPTS:
        return "write_query"
    return END

graph = StateGraph(State)
graph.add_node("write_query", write_query)
graph.add_node("execute_query", execute_query)
graph.add_edge(START, "write_query")
graph.add_edge("write_query", "execute_query")
graph.add_conditional_edges("execute_query", next_step)
agent = graph.compile()

if __name__ == "__main__":
    result = agent.invoke({"question": input("Ask a question: ")})
    if result["error"]:
        print("Sorry, I couldn't answer that.")
    else:
        print(result["sql"])
        print(result["headers"])
        for row in result["rows"]:
            print(row)