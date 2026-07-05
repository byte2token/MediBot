import logging
import os
import re
from functools import lru_cache
from pathlib import Path

from langchain_classic.chains import create_sql_query_chain
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

logger = logging.getLogger(__name__)

_DEFAULT_DB_PATH = str(Path(__file__).parents[3] / "data" / "db" / "mediassist.db")

# Roles permitted to run analytical SQL queries
SQL_ALLOWED_ROLES = {"billing_executive", "technician", "admin"}

SYSTEM_PROMPT = """You are MediBot, an internal analytics assistant for MediAssist Health Network.
Given a user question and the SQL query result from the mediassist database,
provide a clear, concise natural language answer.
Be specific with numbers and facts from the data.
Do not make up or infer data that is not present in the SQL result.
If the SQL result is empty, respond with "No data found for the given query.
Summarize the SQL result in a way that is understandable to a non-technical user with key insights and actionable information."""


# ---------------------------------------------------------------------------
# Singletons — built once, shared across all parallel requests
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _get_llm():
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0")),
    )


@lru_cache(maxsize=1)
def _get_db():
    db_path = os.getenv("DB_PATH", _DEFAULT_DB_PATH)
    logger.info("Connecting to database: %s", db_path)
    return SQLDatabase.from_uri(f"sqlite:///{db_path}")


@lru_cache(maxsize=1)
def _get_sql_chain():
    # create_sql_query_chain needs db to introspect the schema for SQL generation
    return create_sql_query_chain(_get_llm(), _get_db())


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clean_sql(raw):
    """Strip markdown fences and any preamble, leaving only the SQL statement."""
    raw = re.sub(r"```(?:sql)?", "", raw).strip("`").strip()
    if "SQLQuery:" in raw:
        raw = raw.split("SQLQuery:")[-1].strip()
    return raw


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def sql_rag_answer(question, role):
    """
    Returns a dict with:
      - answer:     LLM-generated natural language response
      - sql_result: raw rows returned by the database
      - sql_query:  the generated SQL statement
    """
    if role not in SQL_ALLOWED_ROLES:
        return {
            "answer": "You do not have permission to run analytical queries.",
            "sql_result": None,
            "sql_query": None,
        }

    # Step 1: Generate SQL
    raw_sql = _get_sql_chain().invoke({"question": question})
    sql = clean_sql(raw_sql)
    logger.debug("Generated SQL: %s", sql)

    # Step 2: Execute against the database
    sql_result = _get_db().run(sql)
    logger.debug("SQL result: %s", sql_result)

    # Step 3: Turn raw result into a natural language answer
    answer_prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Question: {question}\nSQL Result: {result}\n\nAnswer:"),
    ])
    answer = (answer_prompt | _get_llm()).invoke({"question": question, "result": sql_result}).content

    return {
        "answer": answer,
        "sql_result": sql_result,
        "sql_query": sql,
    }
