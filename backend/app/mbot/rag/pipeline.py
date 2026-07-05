import logging

from app.mbot.rag.langchain import build_chain

logger = logging.getLogger(__name__)


def answer_using_retrieval(question, role):
    logger.info("Answering with hybrid retrieval [role=%s]", role)
    result = build_chain(role, use_ranking=False).invoke({"input": question})
    logger.info("Answer: %s", result["answer"])
    return result["answer"]


def answer_using_ranking_retrieval(question, role):
    logger.info("Answering with ranking retrieval [role=%s]", role)
    result = build_chain(role, use_ranking=True).invoke({"input": question})
    logger.info("Answer: %s", result["answer"])
    return result["answer"]

def answer_using_sql_rag(question, role):
    logger.info("Answering with SQL RAG [role=%s]", role)
    from app.mbot.sql_rag.sql_chain import sql_rag_answer
    result = sql_rag_answer(question, role)
    logger.info("Answer: %s", result)
    return result