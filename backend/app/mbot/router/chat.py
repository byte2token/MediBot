import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional

from app.mbot.auth.deps import get_current_user
from app.mbot.rag.ingest import COLLECTION_ACCESS
from app.mbot.rag.pipeline import answer_using_ranking_retrieval, answer_using_sql_rag
from app.mbot.sql_rag.sql_chain import SQL_ALLOWED_ROLES

logger = logging.getLogger(__name__)

router = APIRouter()

_SQL_KEYWORDS = {
    "count", "how many", "total", "average", "sum",
    "statistic", "maximum", "minimum", "per department",
    "breakdown", "report", "trend",
}


def _is_analytical(question):
    q = question.lower()
    return any(kw in q for kw in _SQL_KEYWORDS)


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    question: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"question": "What is the treatment protocol for hypertension?"},
            ]
        }
    }


class ChatResponse(BaseModel):
    answer: str
    route: str
    role: str
    sql_result: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "answer": "The first-line treatment for hypertension includes Amlodipine 5 mg OD ...",
                    "route": "rag",
                    "role": "doctor",
                    "sql_result": None,
                }
            ]
        }
    }


class CollectionsResponse(BaseModel):
    role: str
    collections: List[str]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"role": "doctor", "collections": ["general", "clinical", "nursing"]}
            ]
        }
    }


class ErrorResponse(BaseModel):
    detail: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Ask MediBot a question",
    description=(
        "Submit a question and receive an AI-generated answer grounded in the "
        "documents the caller's role is authorised to access.\n\n"
        "**Routing logic**\n\n"
        "- Questions containing analytical keywords (`count`, `total`, `average`, `how many`, "
        "`sum`, `maximum`, `minimum`, `breakdown`, `report`, `trend`, `statistic`, `per department`) "
        "are routed to the **SQL chain** for roles `billing_executive`, `technician`, and `admin`.\n"
        "- All other questions — and analytical questions from roles without SQL access — "
        "are answered via **hybrid vector RAG** with cross-encoder reranking."
    ),
    responses={
        401: {"model": ErrorResponse, "description": "Missing or invalid token"},
    },
    tags=["chat"],
)
def chat(req: ChatRequest, current_user=Depends(get_current_user)):
    role = current_user["role"]
    question = req.question

    if _is_analytical(question) and role in SQL_ALLOWED_ROLES:
        logger.info("Routing to SQL RAG [role=%s]", role)
        sql = answer_using_sql_rag(question, role)
        return ChatResponse(
            answer=sql["answer"],
            route="sql",
            role=role,
            sql_result=sql["sql_result"],
        )

    logger.info("Routing to vector RAG [role=%s]", role)
    answer = answer_using_ranking_retrieval(question, role)
    return ChatResponse(answer=answer, route="rag", role=role)


@router.get(
    "/collections/{role}",
    response_model=CollectionsResponse,
    summary="List document collections accessible to a role",
    description=(
        "Returns the names of Qdrant collections the given role is authorised to query.\n\n"
        "**RBAC rules**\n\n"
        "- A user can only query their **own role** (token role must match the path `role`).\n"
        "- `admin` can query any role.\n\n"
        "| Role | Collections |\n"
        "|---|---|\n"
        "| `doctor` | general, clinical, nursing |\n"
        "| `nurse` | general, nursing |\n"
        "| `billing_executive` | general, billing |\n"
        "| `technician` | general, equipment |\n"
        "| `admin` | general, clinical, nursing, billing, equipment |"
    ),
    responses={
        401: {"model": ErrorResponse, "description": "Missing or invalid token"},
        403: {"model": ErrorResponse, "description": "Token role does not match requested role"},
    },
    tags=["chat"],
)
def collections(role: str, current_user=Depends(get_current_user)):
    user_role = current_user["role"]

    if user_role != "admin" and user_role != role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view collections for your own role.",
        )

    accessible = [
        collection
        for collection, roles in COLLECTION_ACCESS.items()
        if role in roles
    ]
    return CollectionsResponse(role=role, collections=accessible)
