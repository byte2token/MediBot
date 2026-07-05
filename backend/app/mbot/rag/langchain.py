import logging
from functools import lru_cache

from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate

from app.mbot.llms.llmhelper import _get_llm
from app.mbot.rag.retriveval import get_ranking_retriever, get_retriever

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are MediBot, an internal knowledge assistant for MediAssist Health Network.
Answer questions using ONLY the information provided in the context below.
Do not reveal, guess, or infer information that is not explicitly stated in the context.
If the answer is not in the context, say: "I don't have that information in the documents available to you."
Be concise, accurate, and professional.

Context:
{context}"""


@lru_cache(maxsize=None)
def build_chain(role, use_ranking=False):
    """
    Cached per (role, use_ranking) — max 10 chains (5 roles × 2 retriever types).
    Retriever objects are not hashable so they cannot be lru_cache keys directly;
    role string + flag are used instead and the retriever is built here.
    """
    retriever = get_ranking_retriever(role) if use_ranking else get_retriever(role)
    prompt = ChatPromptTemplate.from_messages([
        ("system", _SYSTEM_PROMPT),
        ("human", "{input}"),
    ])
    qa_chain = create_stuff_documents_chain(_get_llm(), prompt)
    logger.info("Built RAG chain [role=%s, ranking=%s]", role, use_ranking)
    return create_retrieval_chain(retriever, qa_chain)
